from flask import Flask
from flask import request,jsonify
from app.service.messageService import MessageService
from kafka import KafkaProducer
import os
import json
import jsonpickle

app = Flask(__name__)
app.config.from_pyfile('config.py')

messageService = MessageService()
kafka_host = os.getenv('KAFKA_HOST', 'localhost')
kafka_port = os.getenv('KAFKA_PORT', '9092')
kafka_bootstrap_servers = f"{kafka_host}:{kafka_port}"
print("Kafka server is "+kafka_bootstrap_servers)
print("\n")
producer = KafkaProducer(bootstrap_servers=kafka_bootstrap_servers,
                         value_serializer=lambda v: json.dumps(v).encode('utf-8'))

@app.route('/v1/ds/message', methods=['POST'])
def handle_message():
    user_id = request.headers.get('x-user-id')
    if not user_id:
        return jsonify({'error': 'x-user-id header is required'}), 400

    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({'error': 'message field is required'}), 400

    message = data['message']
    result = messageService.process_message(message)

    if result and "error" not in result:
        serialized_result = result.serialize() if hasattr(result, 'serialize') else result
        serialized_result['user_id'] = user_id
        producer.send('expense_service', serialized_result)
        return jsonify(serialized_result), 200
    else:
        return jsonify({'error': 'Invalid message format'}), 400


   

@app.route('/', methods=['GET'])
def handle_get():
        return 'Hello world'


@app.route('/ds/health', methods=['GET'])
def health_check():
        return 'OK'
    

print("Registered routes:", [rule.rule for rule in app.url_map.iter_rules()])




def main():
    app.run(host="localhost", port=8010, debug=True)