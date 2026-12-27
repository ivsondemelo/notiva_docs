
from app import criar_app
from app.models import Documento, ItemDocumento

app = criar_app()

with app.app_context():

    documentos = Documento.query.filter_by(
        tipo="orcamento"
    ).all()

    print("\n===== ORÇAMENTOS CADASTRADOS =====")

    if not documentos:
        print("Nenhum orçamento encontrado.")

    for documento in documentos:

        print("\nNúmero:", documento.numero)
        print("Título:", documento.titulo)
        print("Cliente:", documento.cliente.nome)
        print("Empresa ID:", documento.empresa_id)
        print("Subtotal:", documento.subtotal)
        print("Desconto:", documento.desconto)
        print("Total:", documento.total)

        print("\nItens:")

        for item in documento.itens:
            print("--------------------")
            print("Descrição:", item.descricao)
            print("Quantidade:", item.quantidade)
            print("Preço unitário:", item.preco_unitario)
            print("Desconto:", item.desconto)
            print("Subtotal:", item.subtotal)

    print("\n===== VERIFICAÇÃO FINAL =====")
    print("Total de orçamentos:", len(documentos))
