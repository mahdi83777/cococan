from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.order import PurchaseOrder, OrderItem

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/', methods=['POST'])
@jwt_required()
def create_order():
    user_id = get_jwt_identity()
    data = request.get_json()
    order = PurchaseOrder(user_id=user_id, notes=data.get('notes', ''), total_amount=0)
    db.session.add(order)
    db.session.flush()
    total = 0
    for item in data.get('items', []):
        order_item = OrderItem(
            order_id=order.id,
            product_name=item['product_name'],
            quantity=item['quantity'],
            unit_price=item['unit_price']
        )
        total += item['quantity'] * item['unit_price']
        db.session.add(order_item)
    order.total_amount = total
    db.session.commit()
    return jsonify({'message': 'Order created', 'order': order.to_dict()}), 201

@orders_bp.route('/', methods=['GET'])
@jwt_required()
def get_orders():
    user_id = get_jwt_identity()
    orders = PurchaseOrder.query.filter_by(user_id=user_id).all()
    return jsonify([order.to_dict() for order in orders]), 200

@orders_bp.route('/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    user_id = get_jwt_identity()
    order = PurchaseOrder.query.filter_by(id=order_id, user_id=user_id).first()
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    return jsonify(order.to_dict()), 200

@orders_bp.route('/<int:order_id>/status', methods=['PUT'])
@jwt_required()
def update_status(order_id):
    user_id = get_jwt_identity()
    order = PurchaseOrder.query.filter_by(id=order_id, user_id=user_id).first()
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    data = request.get_json()
    order.status = data['status']
    db.session.commit()
    return jsonify({'message': 'Status updated', 'order': order.to_dict()}), 200

@orders_bp.route('/<int:order_id>', methods=['DELETE'])
@jwt_required()
def delete_order(order_id):
    user_id = get_jwt_identity()
    order = PurchaseOrder.query.filter_by(id=order_id, user_id=user_id).first()
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    db.session.delete(order)
    db.session.commit()
    return jsonify({'message': 'Order deleted'}), 200
