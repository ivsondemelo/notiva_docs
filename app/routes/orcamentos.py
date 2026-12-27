from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Cliente, Documento, ItemDocumento
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import date, datetime
from io import BytesIO
from flask import send_file
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from xml.sax.saxutils import escape
from app.validacoes import status_orcamento_permitido

orcamentos = Blueprint("orcamentos", __name__)


def converter_decimal(valor):
    return Decimal(valor.replace(",", ".")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)



@orcamentos.route("/orcamento/novo", methods=["GET", "POST"])
@login_required
def novo_orcamento():

    empresa_id = current_user.empresa_id

    clientes = Cliente.query.filter_by(
        empresa_id=empresa_id
    ).order_by(Cliente.nome).all()

    if request.method == "POST":

        try:
            cliente_id = int(request.form.get("cliente_id", 0))

            cliente = Cliente.query.filter_by(
                id=cliente_id,
                empresa_id=empresa_id
            ).first()

            if not cliente:
                raise ValueError("Cliente inválido.")

            titulo = request.form.get("titulo", "").strip()
            descricao = request.form.get("descricao", "").strip()

            if not titulo:
                raise ValueError("Informe o título do orçamento.")

            validade_texto = request.form.get("validade", "").strip()
            validade = date.fromisoformat(validade_texto) if validade_texto else None

            desconto_documento = converter_decimal(
                request.form.get("desconto", "0")
            )

            if desconto_documento < 0:
                raise ValueError("Desconto negativo.")

            descricoes = request.form.getlist("descricao_item[]")
            quantidades = request.form.getlist("quantidade[]")
            precos = request.form.getlist("preco_unitario[]")
            descontos = request.form.getlist("desconto_item[]")

            if not descricoes or not (
                len(descricoes) == len(quantidades) ==
                len(precos) == len(descontos)
            ):
                raise ValueError("Informe corretamente os itens.")

            itens = []
            subtotal_documento = Decimal("0.00")

            for i in range(len(descricoes)):

                descricao_item = descricoes[i].strip()

                quantidade = converter_decimal(quantidades[i])
                preco = converter_decimal(precos[i])
                desconto_item = converter_decimal(descontos[i])

                if not descricao_item:
                    raise ValueError("Informe a descrição dos itens.")

                if quantidade <= 0:
                    raise ValueError("Quantidade deve ser maior que zero.")

                if preco < 0 or desconto_item < 0:
                    raise ValueError("Valores negativos não permitidos.")

                subtotal_bruto = (
                    quantidade * preco
                ).quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP
                )

                if desconto_item > subtotal_bruto:
                    raise ValueError("Desconto do item superior ao seu valor.")

                subtotal_item = subtotal_bruto - desconto_item

                subtotal_documento += subtotal_item

                itens.append({
                    "descricao": descricao_item,
                    "quantidade": quantidade,
                    "preco": preco,
                    "desconto": desconto_item,
                    "subtotal": subtotal_item
                })

            if desconto_documento > subtotal_documento:
                raise ValueError("Desconto geral superior ao subtotal.")

            total_documento = subtotal_documento - desconto_documento

            numero = "ORC-" + datetime.now().strftime("%Y%m%d%H%M%S%f")

            documento = Documento(
                empresa_id=empresa_id,
                cliente_id=cliente_id,
                numero=numero,
                tipo="orcamento",
                titulo=titulo,
                descricao=descricao,
                status="rascunho",
                data_emissao=date.today(),
                validade=validade,
                subtotal=subtotal_documento,
                desconto=desconto_documento,
                total=total_documento
            )

            db.session.add(documento)
            db.session.flush()

            for item in itens:

                novo_item = ItemDocumento(
                    documento_id=documento.id,
                    descricao=item["descricao"],
                    quantidade=item["quantidade"],
                    preco_unitario=item["preco"],
                    desconto=item["desconto"],
                    subtotal=item["subtotal"]
                )

                db.session.add(novo_item)

            db.session.commit()

            flash("Orçamento cadastrado com sucesso!", "success")

            return redirect(url_for("orcamentos.novo_orcamento"))

        except (ValueError, InvalidOperation, TypeError, OverflowError):
            db.session.rollback()
            flash("Verifique os dados informados no orçamento.", "danger")

        except Exception:
            db.session.rollback()
            flash("Não foi possível cadastrar o orçamento.", "danger")

    return render_template(
        "documentos/novo_orcamento.html",
        clientes=clientes
    )



@orcamentos.route("/orcamentos", methods=["GET"])
@login_required
def listar_orcamentos():
    empresa_id = current_user.empresa_id

    pesquisa = request.args.get("q", "").strip()
    status = request.args.get("status", "").strip()

    consulta = Documento.query.filter_by(empresa_id=empresa_id, tipo="orcamento")

    if pesquisa:
        consulta = consulta.join(Cliente).filter(
            db.or_(
                Documento.numero.ilike(f"%{pesquisa}%"),
                Cliente.nome.ilike(f"%{pesquisa}%")
            )
        )

    status_validos = ["rascunho", "enviado", "aprovado", "recusado", "cancelado"]

    if status in status_validos:
        consulta = consulta.filter(
            Documento.status == status
        )

    orcamentos_lista = consulta.order_by(
        Documento.data_emissao.desc(),
        Documento.id.desc()
    ).all()

    return render_template(
        "documentos/listar_orcamentos.html",
        orcamentos=orcamentos_lista,
        pesquisa=pesquisa,
        status_selecionado=status
    )


@orcamentos.route("/orcamento/<int:orcamento_id>")
@login_required
def visualizar_orcamento(orcamento_id):

    orcamento = Documento.query.filter_by(id=orcamento_id, empresa_id=current_user.empresa_id, tipo="orcamento").first_or_404()

    return render_template(
        "documentos/detalhes_orcamento.html",
        orcamento=orcamento
    )


@orcamentos.route("/orcamento/<int:orcamento_id>/editar", methods=["GET", "POST"])
@login_required
def editar_orcamento(orcamento_id):

    empresa_id = current_user.empresa_id

    documento = Documento.query.filter_by(id=orcamento_id, empresa_id=empresa_id, tipo="orcamento").first_or_404()

    if documento.status != "rascunho":
        flash("Somente orçamentos em rascunho podem ser editados.", "danger")
        return redirect(url_for("orcamentos.visualizar_orcamento", orcamento_id=orcamento_id))

    clientes = Cliente.query.filter_by(empresa_id=empresa_id).order_by(Cliente.nome).all()

    if request.method == "POST":

        try:
            cliente_id = int(request.form.get("cliente_id", 0))
            cliente = Cliente.query.filter_by(id=cliente_id, empresa_id=empresa_id).first()

            if not cliente:
                raise ValueError("Cliente inválido.")

            titulo = request.form.get("titulo", "").strip()
            descricao = request.form.get("descricao", "").strip()

            if not titulo:
                raise ValueError("Informe o título do orcamento.")

            validade_texto = request.form.get("validade", "").strip()
            validade = date.fromisoformat(validade_texto) if validade_texto else None

            desconto_documento = converter_decimal(
                request.form.get("desconto", "0")
            )

            if desconto_documento < 0:
                raise ValueError("Desconto geral negativo.")

            descricoes = request.form.getlist("descricao_item[]")
            quantidades = request.form.getlist("quantidade[]")
            precos = request.form.getlist("preco_unitario[]")
            descontos = request.form.getlist("desconto_item[]")

            if not descricoes or not (
                len(descricoes) == len(quantidades) ==
                len(precos) == len(descontos)
            ):
                raise ValueError("Informe corretamente os itens.")

            itens = []
            subtotal_documento = Decimal("0.00")

            for i in range(len(descricoes)):
                descricao_item = descricoes[i].strip()

                quantidade = converter_decimal(quantidades[i])
                preco = converter_decimal(precos[i])
                desconto_item = converter_decimal(descontos[i])

                if not descricao_item:
                    raise ValueError("Informe a descrição dos itens.")

                if quantidade <= 0:
                    raise ValueError("Quantidade deve ser maior que zero.")

                if preco < 0 or desconto_item < 0:
                    raise ValueError("Valores negativos não são permitidos.")

                subtotal_bruto = (quantidade * preco).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

                if desconto_item > subtotal_bruto:
                    raise ValueError("Desconto superior ao valor do item.")

                subtotal_item = subtotal_bruto - desconto_item
                subtotal_documento += subtotal_item

                itens.append({
                    "descricao": descricao_item,
                    "quantidade": quantidade,
                    "preco": preco,
                    "desconto": desconto_item,
                    "subtotal": subtotal_item
                })

            if desconto_documento > subtotal_documento:
                raise ValueError("Desconto geral superior ao subtotal.")

            total_documento = subtotal_documento - desconto_documento

            documento.cliente_id = cliente_id
            documento.titulo = titulo
            documento.descricao = descricao
            documento.validade = validade
            documento.subtotal = subtotal_documento
            documento.desconto = desconto_documento
            documento.total = total_documento

            documento.itens.clear()

            for item in itens:

                novo_item = ItemDocumento(
                    descricao=item["descricao"],
                    quantidade=item["quantidade"],
                    preco_unitario=item["preco"],
                    desconto=item["desconto"],
                    subtotal=item["subtotal"]
                )

                documento.itens.append(novo_item)

            db.session.commit()
            flash("Orçamento atualizado com sucesso!", "success")

            return redirect(url_for("orcamentos.visualizar_orcamento", orcamento_id=documento.id))

        except (ValueError, InvalidOperation, TypeError, OverflowError):
            db.session.rollback()
            flash("Verifique os dados informados no orçamento.", "danger")

        except Exception:
            db.session.rollback()
            flash("Não foi possível atualizar o orçamento.", "danger")

    return render_template("documentos/editar_orcamento.html", orcamento=documento, clientes=clientes)



@orcamentos.route("/orcamentos/<int:orcamento_id>/excluir", methods=["POST"])
@login_required
def excluir_orcamento(orcamento_id):

    empresa_id = current_user.empresa_id

    documento = Documento.query.filter_by(id=orcamento_id, empresa_id=empresa_id, tipo="orcamento").first_or_404()

    if documento.status != "rascunho":
        flash("Somente orçamentos em rascunho podem ser excluídos.", "danger")
        return redirect(url_for("orcamentos.visualizar_orcamento", orcamento_id=orcamento_id))

    try:
        db.session.delete(documento)
        db.session.commit()

        flash("Orçamento excluído com sucesso!", "success")
        return redirect(url_for("orcamentos.listar_orcamentos"))

    except Exception:
        db.session.rollback()

        flash("Não foi possível excluir o orçamento.", "danger")
        return redirect(url_for("orcamentos.visualizar_orcamento", orcamento_id=orcamento_id))



@orcamentos.route("/orcamentos/<int:orcamento_id>/cancelar", methods=["POST"])
@login_required
def cancelar_orcamento(orcamento_id):

    empresa_id = current_user.empresa_id

    documento = Documento.query.filter_by(
        id=orcamento_id,
        empresa_id=empresa_id,
        tipo="orcamento"
    ).first_or_404()

    if not status_orcamento_permitido(documento.status, "cancelado"):
        flash("O cancnelamento desse orçamento não é permitido", "danger")

        return redirect(url_for("orcamentos.visualizar_orcamento", orcamento_id=orcamento_id))

    try:
        documento.status = "cancelado"
        db.session.commit()

        flash(
            "Orçamento cancelado com sucesso. O histórico foi preservado.",
            "success"
        )

    except Exception:
        db.session.rollback()
        flash("Não foi possível cancelar o orçamento.", "danger")

    return redirect(
        url_for(
            "orcamentos.visualizar_orcamento",
            orcamento_id=orcamento_id
        )
    )


@orcamentos.route(
    "/orcamentos/<int:orcamento_id>/status",
    methods=["POST"]
)
@login_required
def alterar_status_orcamento(orcamento_id):

    empresa_id = current_user.empresa_id

    documento = Documento.query.filter_by(id=orcamento_id, empresa_id=empresa_id,tipo="orcamento").first_or_404()

    novo_status = request.form.get("status", "").strip().lower()

    if not status_orcamento_permitido(documento.status, novo_status):
        flash("Essa alteração de status não é permitida.", "danger"
        )

        return redirect(url_for("orcamentos.visualizar_orcamento", orcamento_id=orcamento_id))

    try:

        documento.status = novo_status

        db.session.commit()

        flash("Status do orçamento atualizado com sucesso!", "success")

    except Exception:

        db.session.rollback()

        flash("Não foi possível atualizar o status do orçamento.", "danger")

    return redirect(
        url_for("orcamentos.visualizar_orcamento",orcamento_id=orcamento_id))


@orcamentos.route("/orcamento/<int:orcamento_id>/pdf")
@login_required
def gerar_pdf_orcamento(orcamento_id):

    orcamento = Documento.query.filter_by(id=orcamento_id, empresa_id=current_user.empresa_id, tipo="orcamento").first_or_404()

    empresa = orcamento.empresa
    cliente = orcamento.cliente


    def formatar_moeda(valor):
        valor = Decimal(str(valor or 0))
        return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def formatar_data(valor):
        return valor.strftime("%d/%m/%Y") if valor else "-"


    arquivo = BytesIO()

    pdf = SimpleDocTemplate(
        arquivo,
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.7 * cm,
        bottomMargin=1.7 * cm
    )

    estilos = getSampleStyleSheet()

    estilo_titulo = ParagraphStyle(
        "TituloOrcamento",
        parent=estilos["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        textColor=colors.HexColor("#1E2938"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    estilo_subtitulo = ParagraphStyle(
        "SubtituloOrcamento",
        parent=estilos["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
        spaceAfter=18
    )

    estilo_secao = ParagraphStyle(
        "SecaoOrcamento",
        parent=estilos["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#1E2938"),
        spaceBefore=12,
        spaceAfter=7
    )

    estilo_texto = ParagraphStyle(
        "TextoOrcamento",
        parent=estilos["Normal"],
        fontSize=9,
        leading=14
    )

    estilo_celula = ParagraphStyle(
        "CelulaOrcamento",
        parent=estilos["Normal"],
        fontSize=8,
        leading=11
    )

    estilo_celula_direita = ParagraphStyle(
        "CelulaDireita",
        parent=estilo_celula,
        alignment=TA_RIGHT
    )

    estilo_cabecalho = ParagraphStyle(
    "CabecalhoTabela",
    parent=estilo_celula,
    textColor=colors.white,
    fontName="Helvetica-Bold"
)

    conteudo = []

    conteudo.append(Paragraph("ORÇAMENTO", estilo_titulo))
    conteudo.append(
        Paragraph(
            f"Número: {escape(orcamento.numero)}",
            estilo_subtitulo
        )
    )

    conteudo.append(Paragraph("DADOS DA EMPRESA", estilo_secao))

    dados_empresa = [
        [
            Paragraph(
                f"<b>{escape(empresa.nome)}</b>",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"Documento: {escape(empresa.documento or '-')}",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"E-mail: {escape(empresa.email or '-')}",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"Telefone: {escape(empresa.telefone or '-')}",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"Endereço: {escape(empresa.endereco or '-')}",
                estilo_texto
            )
        ]
    ]

    tabela_empresa = Table(dados_empresa, colWidths=[17 * cm])

    tabela_empresa.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
    ]))

    conteudo.append(tabela_empresa)

    conteudo.append(Paragraph("DADOS DO CLIENTE", estilo_secao))

    dados_cliente = [
        [
            Paragraph(
                f"<b>{escape(cliente.nome)}</b>",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"Documento: {escape(cliente.documento or '-')}",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"E-mail: {escape(cliente.email or '-')}",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"Telefone: {escape(cliente.telefone or '-')}",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"Endereço: {escape(cliente.endereco or '-')}",
                estilo_texto
            )
        ]
    ]

    tabela_cliente = Table(dados_cliente, colWidths=[17 * cm])

    tabela_cliente.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
    ]))

    conteudo.append(tabela_cliente)

    conteudo.append(Paragraph("INFORMAÇÕES DO ORÇAMENTO", estilo_secao))

    status_legenda = {
        "rascunho": "Rascunho",
        "enviado": "Enviado",
        "aprovado": "Aprovado",
        "recusado": "Recusado",
        "cancelado": "Cancelado"
    }

    status = status_legenda.get(
        orcamento.status,
        orcamento.status.capitalize()
    )

    informacoes = [
        [
            Paragraph(
                f"<b>Título:</b> {escape(orcamento.titulo)}",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"<b>Data de emissão:</b> {formatar_data(orcamento.data_emissao)}",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"<b>Validade:</b> {formatar_data(orcamento.validade)}",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"<b>Status:</b> {escape(status)}",
                estilo_texto
            )
        ],
        [
            Paragraph(
                f"<b>Descrição:</b> {escape(orcamento.descricao or 'Nenhuma descrição informada.')}",
                estilo_texto
            )
        ]
    ]

    tabela_informacoes = Table(informacoes, colWidths=[17 * cm])

    tabela_informacoes.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4)
    ]))

    conteudo.append(tabela_informacoes)


    conteudo.append(Paragraph("ITENS DO ORÇAMENTO", estilo_secao))

    cabecalho = [
        "Descrição",
        "Quantidade",
        "Preço unitário",
        "Desconto",
        "Subtotal"
    ]

    linhas_itens = [[
        Paragraph(texto, estilo_cabecalho)
        for texto in cabecalho
    ]]

    for item in orcamento.itens:

        quantidade = Decimal(str(item.quantidade))
        quantidade_formatada = f"{quantidade:.2f}".replace(".", ",")

        linhas_itens.append([
            Paragraph(escape(item.descricao), estilo_celula),
            Paragraph(quantidade_formatada, estilo_celula_direita),
            Paragraph(formatar_moeda(item.preco_unitario), estilo_celula_direita),
            Paragraph(formatar_moeda(item.desconto), estilo_celula_direita),
            Paragraph(formatar_moeda(item.subtotal), estilo_celula_direita)
        ])

    tabela_itens = Table(
        linhas_itens,
        colWidths=[6.1 * cm, 2.0 * cm, 3.0 * cm, 2.6 * cm, 3.3 * cm],
        repeatRows=1
    )

    tabela_itens.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F8FAFC")
        ])
    ]))

    conteudo.append(tabela_itens)

    conteudo.append(Paragraph("RESUMO FINANCEIRO", estilo_secao))

    resumo = [
        [
            Paragraph("Subtotal", estilo_texto),
            Paragraph(
                f"<b>{formatar_moeda(orcamento.subtotal)}</b>",
                estilo_celula_direita
            )
        ],
        [
            Paragraph("Desconto geral", estilo_texto),
            Paragraph(
                formatar_moeda(orcamento.desconto),
                estilo_celula_direita
            )
        ],
        [
            Paragraph("<b>TOTAL</b>", estilo_texto),
            Paragraph(
                f"<b>{formatar_moeda(orcamento.total)}</b>",
                estilo_celula_direita
            )
        ]
    ]

    tabela_resumo = Table(
        resumo,
        colWidths=[12 * cm, 5 * cm]
    )

    tabela_resumo.setStyle(TableStyle([
        ("LINEABOVE", (0, 2), (-1, 2), 1, colors.HexColor("#1E293B")),
        ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#F1F5F9")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    conteudo.append(tabela_resumo)


    conteudo.append(Spacer(1, 25))
    conteudo.append(
        Paragraph(
            "Documento gerado pelo Notiva Docs.",
            estilo_subtitulo
        )
    )

    pdf.build(conteudo)

    arquivo.seek(0)

    return send_file(
        arquivo,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"orcamento_{orcamento.numero}.pdf"
    )