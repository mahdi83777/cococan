from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.invoice import Invoice
from app.models.order import PurchaseOrder
from datetime import datetime

invoices_bp = Blueprint('invoices', __name__)

@invoices_bp.route('/<int:order_id>', methods=['POST'])
@jwt_required()
def create_invoice(order_id):
    user_id = get_jwt_identity()
    order = PurchaseOrder.query.filter_by(id=order_id, user_id=user_id).first()
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    if order.invoice:
        return jsonify({'error': 'Invoice already exists for this order'}), 400
    invoice = Invoice(
        user_id=user_id,
        order_id=order_id,
        amount=order.total_amount,
        due_date=request.get_json().get('due_date')
    )
    db.session.add(invoice)
    db.session.commit()
    return jsonify({'message': 'Invoice created', 'invoice': invoice.to_dict()}), 201

@invoices_bp.route('/', methods=['GET'])
@jwt_required()
def get_invoices():
    user_id = get_jwt_identity()
    invoices = Invoice.query.filter_by(user_id=user_id).all()
    return jsonify([invoice.to_dict() for invoice in invoices]), 200

@invoices_bp.route('/<int:invoice_id>', methods=['GET'])
@jwt_required()
def get_invoice(invoice_id):
    user_id = get_jwt_identity()
    invoice = Invoice.query.filter_by(id=invoice_id, user_id=user_id).first()
    if not invoice:
        return jsonify({'error': 'Invoice not found'}), 404
    return jsonify(invoice.to_dict()), 200

@invoices_bp.route('/<int:invoice_id>/pay', methods=['PUT'])
@jwt_required()
def pay_invoice(invoice_id):
    user_id = get_jwt_identity()
    invoice = Invoice.query.filter_by(id=invoice_id, user_id=user_id).first()
    if not invoice:
        return jsonify({'error': 'Invoice not found'}), 404
    if invoice.status == 'paid':
        return jsonify({'error': 'Invoice already paid'}), 400
    invoice.status = 'paid'
    invoice.paid_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'message': 'Invoice marked as paid', 'invoice': invoice.to_dict()}), 200
