
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models import Empresa, Usuario
from app.validacoes import email_valido

auth = Blueprint("auth", __name__)


@auth.route("/cadastro", methods=["GET", "POST"])
def cadastro():

    if current_user.is_authenticated:
        return redirect(url_for("inicio"))

    if request.method == "POST":

        nome_empresa = request.form.get("nome_empresa", "").strip()
        nome_usuario = request.form.get("nome_usuario", "").strip()
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        documento = request.form.get("documento", "").strip()

        if not nome_empresa or not nome_usuario or not email or not senha:
            flash("Preencha todos os campos obrigatórios.", "danger")
            return redirect(url_for("auth.cadastro"))

        if len(senha) < 8:
            flash("A senha deve ter pelo menos 8 caracteres.", "danger")
            return redirect(url_for("auth.cadastro"))

        usuario_existente = Usuario.query.filter_by(email=email).first()

        if usuario_existente:
            flash("Este e-mail já está cadastrado.", "warning")
            return redirect(url_for("auth.cadastro"))

        if not email_valido(email):
            flash("Informe um endereço de e-mail válido.", "danger")
            return redirect(url_for("auth.cadastro"))

        try:
            empresa = Empresa(
                nome=nome_empresa,
                documento=documento or None
            )

            db.session.add(empresa)
            db.session.flush()

            usuario = Usuario(
                nome=nome_usuario,
                email=email,
                empresa=empresa,
                papel="administrador"
            )

            usuario.definir_senha(senha)

            db.session.add(usuario)
            db.session.commit()

            login_user(usuario)

            flash("Conta criada com sucesso!", "success")
            return redirect(url_for("inicio"))

        except Exception:
            db.session.rollback()
            flash(
                "Não foi possível criar a conta. Verifique os dados informados.",
                "danger"
            )

    return render_template("cadastro.html")


@auth.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("inicio"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")

        usuario = Usuario.query.filter_by(email=email).first()

        if usuario and usuario.is_active and usuario.verificar_senha(senha):
            login_user(usuario)
            return redirect(url_for("inicio"))

        flash("E-mail ou senha incorretos.", "danger")

    return render_template("login.html")


@auth.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()
    flash("Você saiu da sua conta.", "success")

    return redirect(url_for("auth.login"))
