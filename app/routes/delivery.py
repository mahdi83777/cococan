from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.delivery import Delivery
from app.models.order import PurchaseOrder
from datetime import datetime

delivery_bp = Blueprint('delivery', __name__)

@delivery_bp.route('/<int:order_id>', methods=['POST'])
@jwt_required()
def create_delivery(order_id):
    user_id = get_jwt_identity()
    order = PurchaseOrder.query.filter_by(id=order_id, user_id=user_id).first()
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    if order.delivery:
        return jsonify({'error': 'Delivery already exists for this order'}), 400
    data = request.get_json()
    delivery = Delivery(
        order_id=order_id,
        address=data['address'],
        driver_name=data.get('driver_name'),
        estimated_delivery=data.get('estimated_delivery')
    )
    db.session.add(delivery)
    db.session.commit()
    return jsonify({'message': 'Delivery created', 'delivery': delivery.to_dict()}), 201

@delivery_bp.route('/<int:order_id>', methods=['GET'])
@jwt_required()
def get_delivery(order_id):
    user_id = get_jwt_identity()
    order = PurchaseOrder.query.filter_by(id=order_id, user_id=user_id).first()
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    if not order.delivery:
        return jsonify({'error': 'No delivery found for this order'}), 404
    return jsonify(order.delivery.to_dict()), 200

@delivery_bp.route('/<int:order_id>/status', methods=['PUT'])
@jwt_required()
def update_delivery_status(order_id):
    user_id = get_jwt_identity()
    order = PurchaseOrder.query.filter_by(id=order_id, user_id=user_id).first()
    if not order or not order.delivery:
        return jsonify({'error': 'Delivery not found'}), 404
    data = request.get_json()
    delivery = order.delivery
    delivery.status = data['status']
    if data['status'] == 'delivered':
        delivery.delivered_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'message': 'Delivery status updated', 'delivery': delivery.to_dict()}), 200

@delivery_bp.route('/<int:order_id>/driver', methods=['PUT'])
@jwt_required()
def assign_driver(order_id):
    user_id = get_jwt_identity()
    order = PurchaseOrder.query.filter_by(id=order_id, user_id=user_id).first()
    if not order or not order.delivery:
        return jsonify({'error': 'Delivery not found'}), 404
    data = request.get_json()
    order.delivery.driver_name = data['driver_name']
    db.session.commit()
    return jsonify({'message': 'Driver assigned', 'delivery': order.delivery.to_dict()}), 200
