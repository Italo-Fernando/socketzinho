from browser import ajax, bind, document, html


def on_complete(req):
    document['rapaiz'] <= html.P(req.text)


@bind('#btn', 'click')
def on_click(event):
    ajax.get('/dynamic/dado', oncomplete=on_complete)
