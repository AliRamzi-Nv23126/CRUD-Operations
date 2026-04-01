from flask import Flask, request, jsonify, abort

app = Flask(__name__)

# simple in-memory storage
TASKS = []
NEXT_ID = 1

@app.route('/tasks', methods=['GET'])
def get_tasks():
    return jsonify(TASKS)

@app.route('/tasks', methods=['POST'])
def create_task():
    global NEXT_ID
    data = request.get_json() or {}
    title = data.get('title')
    if not title:
        return jsonify({'error': 'title required'}), 400

    task = {'id': NEXT_ID, 'title': title}
    TASKS.append(task)
    NEXT_ID += 1
    return jsonify(task), 201

@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json() or {}
    title = data.get('title')
    if not title:
        return jsonify({'error': 'title required'}), 400

    for task in TASKS:
        if task['id'] == task_id:
            task['title'] = title
            return jsonify(task)

    abort(404)

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    global TASKS
    before = len(TASKS)
    TASKS = [task for task in TASKS if task['id'] != task_id]
    if len(TASKS) == before:
        abort(404)
    return '', 204

if __name__ == '__main__':
    app.run(debug=True)
