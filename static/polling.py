from browser import ajax, bind, document, html, timer

def on_complete(req):
    document["rapaiz"] <= html.P(req.text)

def make_request():
    ajax.get("/dynamic/dado", oncomplete=on_complete)
    timer.set_timeout(make_request,2000)

make_request()