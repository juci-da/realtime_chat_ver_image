from flask import Flask,render_template
from flask_socketio import SocketIO,emit
from datetime import datetime
from pymongo import MongoClient
import base64
import gridfs
import bson

app = Flask(__name__)

socketio =SocketIO(app)

mongo_uri ="mongodb+srv://ktiysdayo_db_user:jucidayo08041602@cluster0.ju6so01.mongodb.net/?appName=Cluster0"
client = MongoClient(mongo_uri)
db=client["SNS"]

fs = gridfs.GridFS(db)

@app.route("/")
def index():
    return render_template("index.html")

@socketio.on('load messages')
def load_messages():
    messages =db.images.find().sort('_id',-1).limit(3)
    messages = list(messages)[::-1]
    messages_return = [{'message':message['message'],
                        'image_data':get_image_data(message['image_id'])}
                        for message in messages]
    emit('load all messages',messages_return)

def get_image_data(image_id):
    image_file =fs.get(image_id).read()
    image_base64=base64.b64encode(image_file)
    return image_base64.decode('utf-8')
    
@socketio.on('send message')
def send_message(data):
    message =data['message']
    image_data =data['image_data']
    image_name = data['image_name']

    image_bytes =base64.b64decode(image_data.split(',')[1])
    image_id =fs.put(image_bytes,image_name=image_name)

    image_record = {
        'image_name':image_name,
        'image_id':image_id,
        'message':message
    }
    db.images.insert_one(image_record)

    emit('load one message',{"message":message,"image_data":get_image_data(image_id)} ,broadcast=True)

if __name__ == "__main__":
    socketio.run(app,debug=True)