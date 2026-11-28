from flask import Flask, render_template

# правильная папка для шаблонов
app = Flask(__name__, template_folder='/storage')

# поменяли на корневой адрес
@app.route('/')
def hello_world():
    # добавили параметр source_app, чтобы различать приложения
    return render_template('index.html', source_app='app2')


if __name__ == '__main__':
   app.run(debug=True, host='0.0.0.0', port=80)
