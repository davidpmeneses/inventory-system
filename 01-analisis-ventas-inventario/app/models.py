from datetime import date

from app.extensions import db


class Producto(db.Model):
    __tablename__ = "productos"

    id = db.Column(db.String(20), primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    categoria = db.Column(db.String(80), nullable=False)
    precio_unitario = db.Column(db.Float, nullable=False)
    moneda = db.Column(db.String(8), nullable=False, default="COP")
    demanda = db.Column(db.String(10), nullable=False, default="media")
    stock = db.Column(db.Integer, nullable=False, default=0)

    pedidos = db.relationship("Pedido", back_populates="producto")


class Ciudad(db.Model):
    __tablename__ = "ciudades"

    id = db.Column(db.Integer, primary_key=True)
    ciudad = db.Column(db.String(80), nullable=False)
    sector = db.Column(db.String(80), nullable=False)
    peso_participacion = db.Column(db.Float, nullable=False, default=10)
    prob_entrega_tarde = db.Column(db.Float, nullable=False, default=0.10)

    pedidos = db.relationship("Pedido", back_populates="ciudad")
    clientes = db.relationship("Cliente", back_populates="ciudad")


class Cliente(db.Model):
    __tablename__ = "clientes"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    direccion = db.Column(db.String(200))
    ciudad_id = db.Column(db.Integer, db.ForeignKey("ciudades.id"), nullable=False)
    fecha_registro = db.Column(db.Date, nullable=False, default=date.today)
    peso_compra = db.Column(db.Float, nullable=False, default=1.0)

    ciudad = db.relationship("Ciudad", back_populates="clientes")
    pedidos = db.relationship("Pedido", back_populates="cliente")


class Pedido(db.Model):
    __tablename__ = "pedidos"

    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.Date, nullable=False, index=True)
    cantidad = db.Column(db.Integer, nullable=False)
    estado_entrega = db.Column(db.String(20), nullable=False)

    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False, index=True)
    producto_id = db.Column(db.String(20), db.ForeignKey("productos.id"), nullable=False, index=True)
    ciudad_id = db.Column(db.Integer, db.ForeignKey("ciudades.id"), nullable=False, index=True)

    cliente = db.relationship("Cliente", back_populates="pedidos")
    producto = db.relationship("Producto", back_populates="pedidos")
    ciudad = db.relationship("Ciudad", back_populates="pedidos")


class ConfigEntry(db.Model):
    __tablename__ = "configuracion"

    clave = db.Column(db.String(60), primary_key=True)
    valor = db.Column(db.Text, nullable=False)
