from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Empresa, Cliente, Usuario
from app.validacoes import email_valido

cadastros = Blueprint("cadastros", __name__)

@cadastros.route("/usuarios")
@login_required
def listar_usuarios():

    if current_user.papel != "administrador":
        flash("Acessoo permitido apenas ao administrador.")
        return redirect(url_for("inicio"))

    usuarios = Usuario.query.filter_by(empresa_id=current_user.empresa.id).order_by(Usuario.nome).all()

    return render_template("usuarios.html", usuarios=usuarios)


@cadastros.route("/usuario/novo", methods=["GET", "POST"])
@login_required
def cadastrar_usuario():

    if current_user.papel != "administrador":
        flash("Apenas o administrador pode cadastrar usuários.")
        return redirect(url_for("inicio"))

    if request.method == "POST":

        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        papel = request.form.get("papel", "").strip()

        if not nome or not email:
            flash("Preencha os campos obrigatórios.")
            return redirect(url_for("cadastros.cadastrar_usuario"))

        if len(senha) < 8:
            flash("A senha deve ter pelo menos 8 caracteres.")
            return redirect(url_for("cadastros.cadastrar_usuario"))

        if papel not in ["administrador", "funcionario"]:
            flash("Perfil de acesso inválido.")
            return redirect(url_for("cadastros.cadastrar_usuario"))
        

        existente = Usuario.query.filter_by(email=email).first()

        if existente:
            flash("Este e-mail já está cadastrado.")
            return redirect(url_for("cadastros.cadastrar_usuario"))

        if not email_valido(email):
            flash("Informe um endereço de e-mail válido.", "danger")
            return redirect(url_for("cadastros.cadastrar_usuario"))


        usuario = Usuario(nome=nome, email=email, empresa_id=current_user.empresa_id, papel=papel)
        
        usuario.definir_senha(senha)
        
        db.session.add(usuario)

        try:
            db.session.commit()
            flash("Usuário cadastrado com sucesso!")
            return redirect(url_for("cadastros.listar_usuarios"))

        except Exception:
            db.session.rollback()
            flash("Não foi possível cadastrar o usuário.")

    return render_template("cadastrar_usuario.html")



@cadastros.route("/usuario/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar_usuario(id):

    if current_user.papel != "administrador":
        flash("Acesso não autorizado.", "danger")
        return redirect(url_for("inicio"))

    usuario = Usuario.query.filter_by(
        id=id,
        empresa_id=current_user.empresa_id
    ).first_or_404()

    if request.method == "POST":

        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        papel = request.form.get("papel", "").strip()
        senha = request.form.get("senha", "").strip()

        # Validar campos obrigatórios
        if not nome or not email:
            flash("Preencha os campos obrigatórios.", "danger")
            return redirect(url_for("cadastros.editar_usuario", id=id))

        # Validar perfil
        if papel not in ["administrador", "funcionario"]:
            flash("Perfil de acesso inválido.", "danger")
            return redirect(url_for("cadastros.editar_usuario", id=id))

        # Verificar e-mail duplicado na empresa
        existente = Usuario.query.filter(
            Usuario.email == email,
            Usuario.empresa_id == current_user.empresa_id,
            Usuario.id != id
        ).first()

        if existente:
            flash("Este e-mail já pertence a outro usuário.", "danger")
            return redirect(url_for("cadastros.editar_usuario", id=id))

        # Impedir que o administrador remova seu próprio perfil
        if usuario.id == current_user.id and papel != "administrador":
            flash("Você não pode remover seu próprio perfil de administrador.", "danger")
            return redirect(url_for("cadastros.editar_usuario", id=id))

        # Garantir que exista pelo menos um administrador ativo
        if usuario.papel == "administrador" and papel != "administrador" and usuario.ativo:

            administradores = Usuario.query.filter_by(
                empresa_id=current_user.empresa_id,
                papel="administrador",
                ativo=True
            ).count()

            if administradores <= 1:
                flash("A empresa precisa de pelo menos um administrador.", "danger")
                return redirect(url_for("cadastros.editar_usuario", id=id))

        # Atualizar dados
        usuario.nome = nome
        usuario.email = email
        usuario.papel = papel

        # Alterar senha somente se um novo valor for informado
        if senha:
            if len(senha) < 8:
                flash("A nova senha deve ter pelo menos 8 caracteres.", "danger")
                return redirect(url_for("cadastros.editar_usuario", id=id))

            usuario.definir_senha(senha)

        try:
            db.session.commit()
            flash("Usuário atualizado com sucesso!", "success")
            return redirect(url_for("cadastros.listar_usuarios"))

        except Exception as erro:
            db.session.rollback()
            print(f"Erro ao atualizar usuário: {erro}")
            flash("Não foi possível atualizar o usuário.", "danger")

    return render_template(
        "editar_usuario.html",
        usuario=usuario
    )



@cadastros.route("/usuario/desativar/<int:id>", methods=["POST"])
@login_required
def desativar_usuario(id):

    if current_user.papel != "administrador":
        flash("Acesso não autorizado.")
        return redirect(url_for("inicio"))

    usuario = Usuario.query.filter_by(id=id, empresa_id=current_user.empresa_id).first_or_404()

    if usuario.id == current_user.id:
        flash("Você não pode desativar a própria conta.")
        return redirect(url_for("cadastros.listar_usuarios"))

    if usuario.papel == "administrador":

        adminstradores = Usuario.query.filter_by(empresa_id=current_user.empresa_id, papel="administrador", ativo=True).count()

        if adminstradores <= 1:
            flash("A empresa precisa manter pelo menos um administrador.")
            return redirect(url_for("cadastros.listar_usuarios"))

    usuario.ativo = False

    db.session.commit()

    flash("Usuário desativado com sucesso!")

    return redirect(url_for("cadastros.listar_usuarios"))



@cadastros.route("/empresa", methods=["GET"])
@login_required
def cadastrar_empresa():

    empresa = db.session.get(Empresa, current_user.empresa_id)

    if not empresa:
        flash("Empresa não encontrada.")
        return redirect(url_for("inicio"))

    return render_template("empresa.html",empresa=empresa)


@cadastros.route("/empresa/editar", methods=["GET", "POST"])
@login_required
def editar_empresa():

    if current_user.papel != "administrador":
        flash("Você não tem permissão para editar a empresa.")
        return redirect(url_for("inicio"))

    empresa = db.session.get(Empresa, current_user.empresa_id)

    if not empresa:
        flash("Empresa não encontrada.")
        return redirect(url_for("inicio"))

    if request.method == "POST":

        nome = request.form["nome"].strip()
        documento = request.form["documento"].strip()
        email = request.form.get("email", "").strip().lower()
        telefone = request.form["telefone"].strip()
        endereco = request.form["endereco"].strip()

        if not nome:
            flash("O nome da empresa é obrigatório.")
            return redirect(url_for("cadastros.editar_empresa"))

        if email and not email_valido(email):
            flash("Informe um endereço de e-mail válido.", "danger")
            return redirect(url_for("cadastros.editar_empresa"))

        empresa.nome = nome
        empresa.documento = documento or None
        empresa.email = email
        empresa.telefone = telefone
        empresa.endereco = endereco

        try:
            db.session.commit()
            flash("Dados da empresa atualizados com sucesso!")

            return redirect(url_for("cadastros.cadastrar_empresa"))

        except Exception:
            db.session.rollback()
            flash("Não foi possível atualizar os dados.")

    return render_template(
        "editar_empresa.html",
        empresa=empresa
    )


@cadastros.route("/clientes")
@login_required
def listar_clientes():
    empresa_id = current_user.empresa_id

    if not empresa_id:
        flash("Cadastre uma empresa primeiro.")
        return redirect(url_for("cadastros.cadastrar_empresa"))

    clientes = Cliente.query.filter_by(empresa_id=empresa_id).all()
    return render_template("clientes.html", clientes=clientes)


@cadastros.route("/cliente/novo", methods=["GET", "POST"])
@login_required
def cadastrar_cliente():
    empresa_id = current_user.empresa_id

    if not empresa_id:
        flash("Cadastre uma empresa primeiro.")
        return redirect(url_for("cadastros.cadastrar_empresa"))

    if request.method == "POST":

        nome = request.form.get("nome", "").strip()
        documento = request.form.get("documento", "").strip()
        email = request.form.get("email", "").strip().lower()
        telefone = request.form.get("telefone", "").strip()
        endereco = request.form.get("endereco", "").strip()

        if not nome:
            flash("O nome do cliente é obrigatório.", "danger")
            return redirect(url_for("cadastros.cadastrar_cliente"))

        if email and not email_valido(email):
            flash("Informe um endereço de e-mail válido.", "danger")
            return redirect(url_for("cadastros.cadastrar_cliente"))

        cliente_existente = Cliente.query.filter_by(empresa_id=empresa_id, documento=documento).first() if documento else None

        if cliente_existente:
            flash("Este cliente já está cadastrado.")
            return redirect(url_for("cadastros.cadastrar_cliente"))

        cliente = Cliente(
            empresa_id=empresa_id,
            nome=nome,
            documento=documento or None,
            email=email,
            telefone=telefone,
            endereco=endereco
)

        db.session.add(cliente)
        db.session.commit()

        flash("Cliente cadastrado com sucesso!")
        return redirect(url_for("cadastros.listar_clientes"))
    
    return render_template("cadastrar_cliente.html")


@cadastros.route("/cliente/editar/<int:id>", methods=["GET", "POST"])
@login_required
def editar_cliente(id):
    empresa_id = current_user.empresa_id

    if not empresa_id:
        flash("Empresa não encontrada.")
        return redirect(url_for("cadastros.cadastrar_empresa"))

    cliente = Cliente.query.filter_by(id=id, empresa_id=empresa_id).first_or_404()

    if request.method == "POST":

        nome = request.form["nome"].strip()
        documento = request.form["documento"].strip()
        email = request.form.get("email", "").strip().lower()
        telefone = request.form["telefone"].strip()
        endereco = request.form["endereco"].strip()

        if not nome:
            flash("O nome do cliente é obrigatório.")
            return redirect(url_for("cadastros.editar_cliente", id=id))

        if email and not email_valido(email):
            flash("Informe um endereço de e-mail válido.", "danger")
            return redirect(url_for("cadastros.editar_cliente", id=id))

        if documento:
            duplicado = Cliente.query.filter(Cliente.empresa_id == empresa_id, Cliente.documento == documento, Cliente.id != id).first()

            if duplicado:
                flash("Já existe outro cliente com esse documento.")
                return redirect(url_for("cadastros.editar_cliente", id=id))

        cliente.nome = nome
        cliente.documento = documento or None
        cliente.email = email
        cliente.telefone = telefone
        cliente.endereco = endereco

        db.session.commit()

        flash("Cliente atualizado com sucesso!")

        return redirect(url_for("cadastros.listar_clientes"))

    return render_template("editar_cliente.html", cliente=cliente)


@cadastros.route("/cliente/excluir/<int:id>", methods=["POST"])
@login_required
def excluir_cliente(id):
    empresa_id = current_user.empresa_id

    if not empresa_id:
        flash("Empresa não encontrada.")
        return redirect(url_for("cadastros.cadastrar_empresa"))

    cliente = Cliente.query.filter_by(id=id, empresa_id=empresa_id).first_or_404()

    if cliente.documentos:
        flash("Não é possível excluir um cliente que possui documentos vinculados.")
        return redirect(url_for("cadastros.listar_clientes"))

    db.session.delete(cliente)
    db.session.commit()

    flash("Cliente excluído com sucesso")

    return redirect(url_for("cadastros.listar_clientes"))