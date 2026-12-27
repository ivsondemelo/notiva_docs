from app import criar_app
from app.extensions import db
from app.models import ItemDocumento
from sqlalchemy import inspect, text

app = criar_app()

with app.app_context():
    inspetor = inspect(db.engine)

    colunas_documentos = [
        coluna["name"]
        for coluna in inspetor.get_columns("documentos")
    ]

    if "desconto" not in colunas_documentos:
        with db.engine.begin() as conexao:
            conexao.execute(text("""
                ALTER TABLE documentos
                ADD COLUMN desconto NUMERIC(10, 2) NOT NULL DEFAULT 0
            """))

        print("Coluna desconto criada em documentos!")


        colunas_itens = [
            coluna["name"]
            for coluna in inspetor.get_columns("itens_documento")
        ]

    if "desconto" not in colunas_itens:
        with db.engine.begin() as conexao:
            conexao.execute(text("""
                ALTER TABLE itens_documento
                ADD COLUMN desconto NUMERIC(10, 2) NOT NULL DEFAULT 0
            """))

        print("Coluna desconto criada em itens_documento!")

    db.create_all()

    print("Estrutura dos orçamentos atualizada!")


    colunas = [
        coluna["name"]
        for coluna in inspetor.get_columns("usuarios")
    ]

    if "papel" not in colunas:
        with db.engine.begin() as conexao:
            conexao.execute(text("""
                ALTER TABLE usuarios
                ADD COLUMN papel VARCHAR(20)
                NOT NULL DEFAULT 'funcionario'
            """))

            print("Coluna papel criada!")

    else:
        print("A coluna papel já existe.")

    with db.engine.begin() as conexao:
        conexao.execute(text("""
            UPDATE usuarios
            SET papel = 'administrador'
            WHERE id = (
                SELECT MIN(id) FROM usuarios
            )
            AND NOT EXISTS (
                SELECT 1 FROM usuarios
                WHERE papel = 'administrador'
            )
        """))

    print("Migração concluída!")

    db.create_all()

    print("Banco de dados atualizado!")