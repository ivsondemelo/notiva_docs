from app import criar_app
from app.extensions import db
from app.models import Empresa, Cliente, Documento, Usuario, ItemDocumento

app = criar_app()

with app.app_context():
    db.create_all()

    print("Banco de dados criado com sucesso!")
    print("Tabelas: empresas, clientes, documentos e usuários.")