"""QR codes de la page TCF IRN : python3 campagne/qr.py (pip install segno)"""
import segno, pathlib
D = pathlib.Path(__file__).parent/'qr'
q = segno.make('https://suplingua.com/tcf-irn/?source=qrcode', error='q', micro=False)
q.save(D/'SupLingua-QR-TCF-IRN.png', scale=40, border=4, dark='#0f2747', light='#ffffff')
q.save(D/'SupLingua-QR-TCF-IRN.svg', scale=10, border=4, dark='#0f2747', light='#ffffff')
