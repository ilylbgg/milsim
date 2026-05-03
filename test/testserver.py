# GOAL / create a MDT Server like roleplay police MDT, but for testing purposes only, to test the MDT client and its features without needing a real MDT server.


import socket
import flask
import threading


ADMIN_PIN = "1234"  # Example admin PIN, you can change this as needed

srv = flask.Flask(__name__)

events = []

@srv.route('/new_event', methods=['POST'])
def new_event():
    # Process the new event data (example: just adding to a list)
    events.append(flask.request.get_json())
    return 'ok', 200

@srv.route('/events', methods=['GET'])
def get_events():
    # Return the list of events as JSON
    return flask.jsonify(events)

if __name__ == '__main__':
    srv.run(port=5000)
