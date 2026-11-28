# Лабораторная работа 10. Docker
## Бурмистрова Юлия, ПМИ, 4 курс

Пробуем сбилдить проект:
```ps
docker compose up --build -d
```
Видим ошибку при запуске nginx:
```ps
Error response from daemon: ports are not available: exposing port TCP 0.0.0.0:445 -> 127.0.0.1:0: listen tcp 0.0.0.0:445: bind: Only one usage of each socket address (protocol/network address/port) is normally permitted.
```

Неправильный порт для HTTPS! Меняем на 443 порт в файлике `docker-compose.yml`.

И еще уберем версию для красоты
```ps
WARN[0000] C:\Users\julia\docker-lab10\docker-compose.yml: the attribute `version` is obsolete, it will be ignored, please remove it to avoid potential confusion 
```

После перезапуска контейнера видим, что `app2` и `nginx` завершаются с ошибкой. Выяснилось, что `app2` пытается запустить `app1.py` --> поменяли CMD на `app2.py` в Dockerfile.

После пересборки контейнер app2 успешно поднялся. Теперь пора чинить `nginx`, в логах видим:
```ps
nginx-1  | nginx: [emerg] host not found in upstream "app" in /etc/nginx/conf.d/default.conf:9
```
В файле `nginx/nginx.conf` обнаруживаем несоответствие upstream-группы и адреса в proxy_pass, меняем `proxy_pass http://app;` на `proxy_pass http://loadbalancer;`. После пересборки замечаем в логах какие-то беды с сертификатом и ключом:
```ps
nginx-1  | nginx: [emerg] cannot load certificate "/etc/nginx/www.example.com.crt": BIO_new_file() failed (SSL: error:80000002:system library::No such file or directory:calling fopen(/etc/nginx/www.example.com.crt, r) error:10000080:BIO routines::no such file)
```
Видим, что они просто не копируются внутрь Docker образа, исправляем это в `nginx\Dockerfile`.
После пересборки все три контейнера имеют статус Up!

![Ошибка 502 на localhost](assets/1.png)

В логах видим, что `app1` и `app2` слушают на портах 8080 и 80 соответсвенно, а в `nginx.conf` указаны 81-е порты -- исправляем.

Посел пересборки -- ошибка 404:

![Ошибка 404 на localhost](assets/2.png)

То есть надо искать проблемы в самих приложениях, а именно в `app1/app1.py` и `app2/app2.py`. Выясняется, что в обоих файлах прописан только маршрут
```
https://localhost/hello
```
И по нему даже что-то открывается, хоть и с другими ошибками про index.html, которые привели к обнаружению следующей ошибки. В двух местах исправлям `@app.route('/hello')` на `@app.route('/')`. 

Ошибка, упомянутая ранее:

![Ошибка TemplateNotFound на localhost/hello ранее](assets/3.png)

В питоновских файлах видим:
```py
app = Flask(__name__)
```
Фласк не сможет найти index.html, потому что он находится в папке storage, а не templates (папка по умолчанию), надо прописать ` template_folder='/storage'` явно (см. файлы). Также только в `app1.py` при вызове функции указан `source_app`, исправляем это в `app2.py` (нам важно различать приложения, чтобы чередовать их при перезагрузки в дальнейшем).

Теперь приветствия чередуются:

![На localhost чередуются приветствия](assets/4.gif)

Чтобы они не выглдели унылым текстом, а были красивыми заголовками, как на скриншоте из репозитория с заданием, немножко чиним index.html (проблема очевидно где-то в нем): убрали лишний слэш. Теперь всё как надо:

![Успех](assets/5.gif)