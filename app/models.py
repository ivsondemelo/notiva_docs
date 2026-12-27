from datetime import date, datetime, timezone
from sqlalchemy import UniqueConstraint, Numeric
from app.extensions import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class Empresa(db.Model):
    __tablename__ = "empresas"

    id = db.Column(db.Integer, primary_key=True)

    nome = db.Column(db.String(150), nullable=False)
    documento = db.Column(db.String(18), unique=True)
    email = db.Column(db.String(120))
    telefone = db.Column(db.String(20))
    endereco = db.Column(db.String(250))
    logotipo = db.Column(db.String(255))

    criada_em = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    clientes = db.relationship("Cliente", back_populates="empresa", cascade="all, delete-orphan")
    documentos = db.relationship("Documento", back_populates="empresa", cascade="all, delete-orphan")


class Cliente(db.Model):
    __tablename__ = "clientes"

    id = db.Column(db.Integer, primary_key=True)
    empresa_id = db.Column(db.Integer, db.ForeignKey("empresas.id"), nullable=False)

    nome = db.Column(db.String(150), nullable=False)
    documento = db.Column(db.String(18))
    email = db.Column(db.String(120))
    telefone = db.Column(db.String(20))
    endereco = db.Column(db.String(250))
    logotipo = db.Column(db.String(255))

    criado_em = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    empresa = db.relationship("Empresa", back_populates="clientes")
    documentos = db.relationship("Documento", back_populates="cliente")
    __table_args__ = (UniqueConstraint("empresa_id", "documento", name="uq_cliente_empresa_documento"),)


class Documento(db.Model):
    __tablename__ = "documentos"

    id = db.Column(db.Integer, primary_key=True)

    empresa_id = db.Column(db.Integer, db.ForeignKey("empresas.id"),nullable=False)
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False)

    numero = db.Column(db.String(30), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    titulo = db.Column(db.String(150), nullable=False)
    descricao = db.Column(db.Text)

    status = db.Column(db.String(20), default="rascunho", nullable=False)
    data_emissao = db.Column(db.Date, default=date.today)
    validade = db.Column(db.Date)
    subtotal = db.Column(db.Numeric(10, 2), default=0, nullable=False)
    desconto = db.Column(db.Numeric(10, 2), default=0, nullable=False)
    total = db.Column(db.Numeric(10, 2), default=0, nullable=False)

    criado_em = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    empresa = db.relationship("Empresa", back_populates="documentos")
    cliente = db.relationship("Cliente", back_populates="documentos")
    itens = db.relationship("ItemDocumento", backref="documento", cascade="all, delete-orphan")

    __table_args__ = (UniqueConstraint("empresa_id", "numero", name="uq_documento_numero"),)


class ItemDocumento(db.Model):
    __tablename__ = "itens_documento"

    id = db.Column(db.Integer, primary_key=True)

    documento_id = db.Column(db.Integer, db.ForeignKey("documentos.id"), nullable=False)
    descricao = db.Column(db.String(250), nullable=False)
    quantidade = db.Column(db.Numeric(10, 2), nullable=False)
    preco_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    desconto = db.Column(db.Numeric(10, 2), default=0, nullable=False)
    subtotal = db.Column(db.Numeric(10, 2), nullable=False)



class Usuario(UserMixin, db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)

    empresa_id = db.Column(db.Integer, db.ForeignKey("empresas.id"), nullable=False)
    nome = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(256), nullable=False)
    papel = db.Column(db.String(20), default="funcionario", nullable=False)
    ativo = db.Column(db.Boolean, default=True, nullable=False)
    
    empresa = db.relationship("Empresa", backref="usuarios")

    def definir_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)

    def verificar_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)

    @property
    def is_active(self):
        return self.ativo