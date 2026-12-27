import io
import urllib.request
from urllib.parse import urlparse

import matplotlib.image
from astropy.io import fits

ALLOWED_SCHEMES = ['http']
ALLOWED_NETLOCS = ['space.astro.cz']

def fits_to_png(environ, start_response):
    url = environ['QUERY_STRING']

    urlp = urlparse(url)
    if not (urlp.netloc in ALLOWED_NETLOCS and urlp.scheme in ALLOWED_SCHEMES):
        start_response('403 Forbidden', [('Content-type', 'text/plain')])
        return [b"FITS URL is bad"]

    try:
        fits_file = fits.open(io.BytesIO(urllib.request.urlopen(url).read()))
        sio = io.BytesIO()

        imunit = None

        for unit in fits_file:
            if unit.data is not None:
                imunit = unit

        matplotlib.image.imsave(sio, imunit.data[::-1,:], format='png', cmap='gnuplot')
    except Exception:
        start_response('500 Internal Server Error', [('Content-type', 'text/plain')])
        return [b"Error"]

    start_response('200 OK', [('Content-type', 'image/png')])
    return [sio.getvalue()]

def main():
    from wsgiref.simple_server import make_server
    import static # https://github.com/lukearno/static

    static = static.Cling('.')

    def app(environ, start_response):
        if environ['PATH_INFO'] == '/f.png':
            return fits_to_png(environ, start_response)

        return static(environ, start_response)
    port = 80
    httpd = make_server('', port, app)
    print("Serving on port {}...".format(port))
    httpd.serve_forever()
    print("End...")

application = fits_to_png

if __name__ == "__main__":
    main()
