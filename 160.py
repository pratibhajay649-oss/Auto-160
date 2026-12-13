import asyncio
try:
    asyncio.get_event_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())
import os
import re
import json
import shutil
import subprocess
import requests
from datetime import datetime, timedelta
from deep_translator import GoogleTranslator
from pyrogram import Client
from pyrogram.errors import PeerIdInvalid
from pyrogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup

os.environ["PATH"] += os.pathsep + "/home/container/.local/bin"

API_ID = int(os.environ.get("API_ID", "37683432"))
API_HASH = os.environ.get("API_HASH", "bf6618cea70053d19e00c243ce3354ef")

MIDDLE_GROUP_ID = -1004292572400
START_MSG_ID = 774

CONVERTER_BOT_1 = "@ConverterNewBot"
CONVERTER_BOT_2 = "@NewVideoConverterBot"
CONVERTER_BOTS = [CONVERTER_BOT_1, CONVERTER_BOT_2]

TARGET_CHANNEL = "@Audiobooks728"
DATA_FILE = "audiobook_history.json"
COOKIES_FILE = "youtube_cookies.txt"
THUMB_DIR = "yt_thumbs"

YT_COOKIES_DATA = """# Netscape HTTP Cookie File
# https://curl.haxx.se/rfc/cookie_spec.html
# This is a generated file! Do not edit.

.bing.com	TRUE	/	TRUE	1819157348	MUID	1278E14A5DDF63230C2AF6ED5C8E62DB
www.bing.com	FALSE	/	FALSE	1819157425	MUIDB	1278E14A5DDF63230C2AF6ED5C8E62DB
.bing.com	TRUE	/	FALSE	0	_EDGE_S	F=1&SID=25D90CC2D71061F41FB01B65D6416048
.bing.com	TRUE	/	FALSE	1819157348	_EDGE_V	1
.bing.com	TRUE	/	TRUE	1820021348	SRCHD	AF=CHROMN
.bing.com	TRUE	/	TRUE	1820021348	SRCHUID	V=2&GUID=4DD067888C4642C5808DFA1573E49EBB&dmnchg=1
.bing.com	TRUE	/	FALSE	1785468548	ak_bmsc	277F57508C2DC30648DCF78D60E7F147~000000000000000000000000000000~YAAQTIksMaINCIifAQAAFBnKtQBaShgrl366YMJP4afsojK+V/UWGlGNwdb7OmEnP3/SKQbnadqoWYznJqHheDz6GFFYAWz4oAgTnGOf8Bk1qsJ2uIXbuq1oYFqbW677cEpgPQCouAeiOMloVMw8rV9gzw2QaCyYVLfw+nRkmxfm6Uli5nHYSTB2nibjMHh//YdYw32pyRcWu0aNANlTiDnhhro1ZTZjC8Z/EmpbTRLg8kFBp3uFGuV1Hd/rB7wP29bYptnv69w7ZqX+9kuoZPYZRFtE9SyBqQ1jCBwDneRyyV3ce6UK9YF9RrDtzfxxNl9PtxPX1DlfGcuEJxJ0DIO+O5H9YwngnhQc4+4sXmBx3drudDe0nkN51gND7MLLAFobp/FWFaxUb9AxkZPkPGGW
www.bing.com	FALSE	/	TRUE	1785462250	.MSA.Auth.Nonce.CfDJ8A8rLfEh4ZdMhJ19YNJ4FtTsTmJRgt6V4t3n4pKlQuKmD27xxKepHXlsu2kFpgSLGXl-cNvnBHBYRPB5p5MAXUeCxgMHdzPp_WvsS5fcsmRZfjC6CFryJajCs9KN3MtXxdl0Sly4bbMOOZo7VZ59aTSQ-XsbTSbTA9JPKxyv09n1tGZ6B2JxVCYBhU0-Wd66VhXDjtCDsHHQ-Koj9Uu4CBbeePV-P47-ZzgFlgMXf_BTlyN57QGM4TuRm0KyTc6hcf35xj4N-1tw_lzP_RnyOac	N
www.bing.com	FALSE	/	TRUE	1785462250	.MSA.Auth.Correlation.2NBUWskTQjGpIqrwlzgp7yruYH9iexw8QNy32vOG9CI	N
.bing.com	TRUE	/	TRUE	0	_SS	PC=U316&SID=25D90CC2D71061F41FB01B65D6416048&fldcp=7
www.bing.com	FALSE	/	TRUE	1785462259	.MSA.Auth.Nonce.CfDJ8A8rLfEh4ZdMhJ19YNJ4FtRiYGDALAz8vlEP3svIfJJOqiWlOO6s9i9BHN_2my-ZtIWK0VEVc04tzIzqTXPB2OwvpMMM8Zn0mu525k6pQnAlyDtbBTOQoDA4_cgONLPcoZRgBy581_wZ53XGuqs_aO5DH6Gf-KzLx8VzIIoNP2oCr9jz6h-UKrHB6MJZ0pvVsT33Xt_b9GF2lDlbf6vhS3yW3Iy05zT0o57OxcATl4oPmhDRKnwqWTuI19Rr8OqFJunPDBCH7OeTYFubn4TwIIc	N
www.bing.com	FALSE	/	TRUE	1785462259	.MSA.Auth.Correlation.UuQYVDrL_dCv-Jc1KaBktqaAGcgAkoYFhZrt5JWcP8Y	N
www.bing.com	FALSE	/	TRUE	1785462260	.MSA.Auth.Nonce.CfDJ8A8rLfEh4ZdMhJ19YNJ4FtQLvnLOkW1-Sgr_uY716Eou3yL4qPpTl-zwoVRPgIVqbYuN8_9HyVSNBA23HG72b4h0C9ulMnv-yxyVWHGqLqaCt9FaX593RGnJbDkkfrvzWIr2Hsk6pX8A4giVwBU2gO3blvOIQYhNSo7V0xNj-KbstWXHGKBpcvx1FbNLJ3YLGlplAq9uu1ThBr6hAdYhVg1rMaHedUNZCccqk3b04klA-lRaDrsfLwGsHGF0hdAeHn9vF1DoXvwSQt_zOg3SVF4	N
www.bing.com	FALSE	/	TRUE	1785462260	.MSA.Auth.Correlation.Y36FW-GR6jZqIlx4X-wAU8xvRPeTGU0hatfIjjsiCvo	N
.bing.com	TRUE	/	FALSE	1816997371	_clck	1xvx32%5E2%5Eg87%5E0%5E2403
.chromewebstore.google.com	TRUE	/	FALSE	1820021378	_ga	GA1.1.505025007.1785461378
chromewebstore.google.com	FALSE	/	TRUE	1788053380	OTZ	8719290_34_34__34_
accounts.google.com	FALSE	/	TRUE	1788053392	OTZ	8719290_34_34__34_
.google.com	TRUE	/	TRUE	1801272572	NID	533=fBNQlhZp8bExAzxUbPvKnsJNDq-wwRZ1x_bdImv1YvqqgK3ynR9FE9j05wAwj5wo91vcH1TdAwCEIx8UVPxHBfWJcC-ln3My2-qEICJgRh4-iLpm5C1yMT-8QHQHAdq8wVRi47S_ONTOge2bilaTTPRCUG2PNeYMjSR_W8X5xybP6h9gdOOoeCk1vH5I5Sh2Hubjkr7kNdT_nYdMNzGCwpDEhncG3YzVAK8MkUk8lK6tqQpJmdZKwMx6NFoE5yStdK6zmqjGqEG71bgJrdH9jDlrPqNkSfsz1gx2Q8zmNf8WfeFFy_M8u88ssz5zdPyhDCYT8myJITXPPsGhPEp7JLkNbmvm8mRwfAe72qk6EvN-hu4ocN41L-VzggljAL_yQMP3T1YVZzsgQOdlfGAMuoku6ikDKh7d_Flyf6PC-eTwBI3f852xI3riVLsGa-QHguJ0vDAqTXuo38fx5bwTafzS5O3EgaA0SjdB69mfteAyu-qvXdfkxnqPbD-ZbMT6Zf9ez5Nztd6LvkiGNkitr-uXUGi8qNjjUj7RFRZBL68A-h864YPP39rjXQII5yWBfZCVWAaL-E-ywJKB0MmWfa5_RaF_a35yNvqmOiXOdvzd-rjAOs--OQ6Gs07VtDOmZj3xTfV8L6aV
.google.com	TRUE	/	FALSE	1820021408	SID	g.a000BAmTACRf-PIaY_YkFd2pLgTrb7H0V_FZem-yeYEixvEhxZzfS8zHv-oFAbNtaePh9UfsIQACgYKAbMSARESFQHGX2Mi0c7lzpYYqy_I8RXn8CYnARoVAUF8yKprMGilXoxqc_Nu4HN66bRb0076
.google.com	TRUE	/	TRUE	1820021408	__Secure-1PSID	g.a000BAmTACRf-PIaY_YkFd2pLgTrb7H0V_FZem-yeYEixvEhxZzfyepgA7JcKKxJfFvjDM2rLAACgYKAZkSARESFQHGX2MiMVoJQQ5JlZ3dwAOMTzCD5BoVAUF8yKogoUgV-SVBUV4VyPuhR-uZ0076
.google.com	TRUE	/	TRUE	1820021408	__Secure-3PSID	g.a000BAmTACRf-PIaY_YkFd2pLgTrb7H0V_FZem-yeYEixvEhxZzfx3fvld9a73_SRImxzKfiKgACgYKAU4SARESFQHGX2Mi7KnPY02tF_Dygw58sAvODxoVAUF8yKrJBR4NvOeGkEE9n4PyjSWE0076
.google.com	TRUE	/	FALSE	1820021408	HSID	AGEnE61wOw1ZmXnFl
.google.com	TRUE	/	TRUE	1820021408	SSID	A-UM-Hv3G9fEHIeON
.google.com	TRUE	/	FALSE	1820021408	APISID	Jp2UARfFuVRsVci9/ATWmVMryLu9FlT8g7
.google.com	TRUE	/	TRUE	1820021408	SAPISID	ty3TGPV9ctnzAHJL/A0aaZMQfCUh6OKDg5
.google.com	TRUE	/	TRUE	1820021408	__Secure-1PAPISID	ty3TGPV9ctnzAHJL/A0aaZMQfCUh6OKDg5
.google.com	TRUE	/	TRUE	1820021408	__Secure-3PAPISID	ty3TGPV9ctnzAHJL/A0aaZMQfCUh6OKDg5
accounts.google.com	FALSE	/	TRUE	1820021408	__Host-GAPS	1:1u7bfCDnbo5WG4XpuXkJb-60cD-rZGrIthrSgL0X5nsKak6VEeO9rzCQPX-rH9yJ8DjzeLboso-dQVBmZS7ai41MvNGfKA:Bd4e-qn2P9Yaa8PN
accounts.google.com	FALSE	/	TRUE	1820021408	LSID	o.chromewebstore.google.com|s.IN|s.youtube:g.a000BAmTAOjk5TzFNK57iWFQAMhMk3VQgJqzy0GkI2ddSQXvRUCjILosxnoGx4Fgf32T5k0h-QACgYKARQSARESFQHGX2MiTRwDn65JlLHBuBnXudsPJhoVAUF8yKrp4P3S8EfehakRy0qU6zo_0076
accounts.google.com	FALSE	/	TRUE	1820021408	__Host-1PLSID	o.chromewebstore.google.com|s.IN|s.youtube:g.a000BAmTAOjk5TzFNK57iWFQAMhMk3VQgJqzy0GkI2ddSQXvRUCja0BSVuc9YYO6A9hRE7SD8wACgYKAZISARESFQHGX2MiDTDDmJvtQSOGy-vl9-QjmxoVAUF8yKovP1Bl25fyfBklEsZJRwjy0076
accounts.google.com	FALSE	/	TRUE	1820021408	__Host-3PLSID	o.chromewebstore.google.com|s.IN|s.youtube:g.a000BAmTAOjk5TzFNK57iWFQAMhMk3VQgJqzy0GkI2ddSQXvRUCjFWSwAbhmoZ-nVbKizVe4MAACgYKAeQSARESFQHGX2MixkUSFFQZVLeTSsbT45xQOhoVAUF8yKo4jUW0-srqtgTdheQL8GfI0076
accounts.google.com	FALSE	/	TRUE	1820021408	ACCOUNT_CHOOSER	AFx_qI7GNv61ZJ8Xh4fpwQAxsJpuwSz6dRUBkfjfPFoz1zL6iOgia8S2EHPWgmH9ZccKQXOJeQ8q6Sd-INWuuu_iHuQ8pbc2ziKR2F2i2Y-rnFMi9C7JE38hrjB4ZZhfJU0HYujPN1MU
chromewebstore.google.com	FALSE	/	TRUE	1820021409	OSID	g.a000BAmTAPScuVyiVoiCEZ8Y0v_tEW_yPUS_GYC8MoydCg428t1vRcx-P0biXQaezJqeRql8KAACgYKAWISARESFQHGX2Mijch4Eq9V9Be6m7msBuG6WBoVAUF8yKoMVyCQI1-QM0WvTOLlM9vn0076
chromewebstore.google.com	FALSE	/	TRUE	1820021409	__Secure-OSID	g.a000BAmTAPScuVyiVoiCEZ8Y0v_tEW_yPUS_GYC8MoydCg428t1v57DvgtQgnoNKGWZQlnIz_gACgYKAYQSARESFQHGX2MirlPo-AkdT68tR8xKlPIAnRoVAUF8yKq0nj8SzD6PnnTA0nc7erNs0076
.youtube.com	TRUE	/	TRUE	1816997410	__Secure-1PSIDTS	sidts-CjQBPWEu2e2BTc26J8l7L_zSoDzXWkWQNveGVuObrxOrryMHVyAfq528mEPr0OmozpK5_RFCEAA
.youtube.com	TRUE	/	TRUE	1816997410	__Secure-3PSIDTS	sidts-CjQBPWEu2e2BTc26J8l7L_zSoDzXWkWQNveGVuObrxOrryMHVyAfq528mEPr0OmozpK5_RFCEAA
.youtube.com	TRUE	/	FALSE	1820021410	HSID	ANqGTNv_1nmtxlZak
.youtube.com	TRUE	/	TRUE	1820021410	SSID	ALwEPunHfXZZNo9wF
.youtube.com	TRUE	/	FALSE	1820021410	APISID	Jp2UARfFuVRsVci9/ATWmVMryLu9FlT8g7
.youtube.com	TRUE	/	TRUE	1820021410	SAPISID	ty3TGPV9ctnzAHJL/A0aaZMQfCUh6OKDg5
.youtube.com	TRUE	/	TRUE	1820021410	__Secure-1PAPISID	ty3TGPV9ctnzAHJL/A0aaZMQfCUh6OKDg5
.youtube.com	TRUE	/	TRUE	1820021410	__Secure-3PAPISID	ty3TGPV9ctnzAHJL/A0aaZMQfCUh6OKDg5
.youtube.com	TRUE	/	FALSE	1820021410	SID	g.a000BAmTACRf-PIaY_YkFd2pLgTrb7H0V_FZem-yeYEixvEhxZzfS8zHv-oFAbNtaePh9UfsIQACgYKAbMSARESFQHGX2Mi0c7lzpYYqy_I8RXn8CYnARoVAUF8yKprMGilXoxqc_Nu4HN66bRb0076
.youtube.com	TRUE	/	TRUE	1820021410	__Secure-1PSID	g.a000BAmTACRf-PIaY_YkFd2pLgTrb7H0V_FZem-yeYEixvEhxZzfyepgA7JcKKxJfFvjDM2rLAACgYKAZkSARESFQHGX2MiMVoJQQ5JlZ3dwAOMTzCD5BoVAUF8yKogoUgV-SVBUV4VyPuhR-uZ0076
.youtube.com	TRUE	/	TRUE	1820021410	__Secure-3PSID	g.a000BAmTACRf-PIaY_YkFd2pLgTrb7H0V_FZem-yeYEixvEhxZzfx3fvld9a73_SRImxzKfiKgACgYKAU4SARESFQHGX2Mi7KnPY02tF_Dygw58sAvODxoVAUF8yKrJBR4NvOeGkEE9n4PyjSWE0076
.google.co.in	TRUE	/	FALSE	1820021411	HSID	ANqGTNv_1nmtxlZak
.google.co.in	TRUE	/	TRUE	1820021411	SSID	ALwEPunHfXZZNo9wF
.google.co.in	TRUE	/	FALSE	1820021411	APISID	Jp2UARfFuVRsVci9/ATWmVMryLu9FlT8g7
.google.co.in	TRUE	/	TRUE	1820021411	SAPISID	ty3TGPV9ctnzAHJL/A0aaZMQfCUh6OKDg5
.google.co.in	TRUE	/	TRUE	1820021411	__Secure-1PAPISID	ty3TGPV9ctnzAHJL/A0aaZMQfCUh6OKDg5
.google.co.in	TRUE	/	TRUE	1820021411	__Secure-3PAPISID	ty3TGPV9ctnzAHJL/A0aaZMQfCUh6OKDg5
.google.co.in	TRUE	/	TRUE	1801272611	NID	533=QChovANx86Hxv2lrtt6pPXKgSUmzU4juqKRSh2OQrADiAcMOMzhlN9yF1eJX9d75ezN5ZqB2-nUEkbp6ivrUim9PMeWYkW8QVcRtE6cR5SS3M0jt_k1c3-43i1wBj1FlABocxnenp6FK9fyKd0bgF0FYKGRiexaMNwr6AxZ7ddQ_jsgk6DzuQdXSiQFViFCTdYNMydoFqQzs_H5JFA
.google.co.in	TRUE	/	FALSE	1820021411	SID	g.a000BAmTACRf-PIaY_YkFd2pLgTrb7H0V_FZem-yeYEixvEhxZzfS8zHv-oFAbNtaePh9UfsIQACgYKAbMSARESFQHGX2Mi0c7lzpYYqy_I8RXn8CYnARoVAUF8yKprMGilXoxqc_Nu4HN66bRb0076
.google.co.in	TRUE	/	TRUE	1820021411	__Secure-1PSID	g.a000BAmTACRf-PIaY_YkFd2pLgTrb7H0V_FZem-yeYEixvEhxZzfyepgA7JcKKxJfFvjDM2rLAACgYKAZkSARESFQHGX2MiMVoJQQ5JlZ3dwAOMTzCD5BoVAUF8yKogoUgV-SVBUV4VyPuhR-uZ0076
.google.co.in	TRUE	/	TRUE	1820021411	__Secure-3PSID	g.a000BAmTACRf-PIaY_YkFd2pLgTrb7H0V_FZem-yeYEixvEhxZzfx3fvld9a73_SRImxzKfiKgACgYKAU4SARESFQHGX2Mi7KnPY02tF_Dygw58sAvODxoVAUF8yKrJBR4NvOeGkEE9n4PyjSWE0076
.google.com	TRUE	/	FALSE	1816997419	SIDCC	AKEyXzUOjvTKRIeGYMoGSLkeLrDalIclUA0s3XfiVnlolO32SlXCveUh55aHj5dY0NJGVv_R
.google.com	TRUE	/	TRUE	1816997419	__Secure-1PSIDCC	AKEyXzV1U5WcGfLUACaW1LBowbMj9lCvTk5Pb9VK-XIr-DtwQ0BQVk4x98AVF9Db8DlW0emruA
.google.com	TRUE	/	TRUE	1816997419	__Secure-3PSIDCC	AKEyXzV0dI134w9QvjboDXmEo8frupl9CyYBJihCKaa6l9LUW4ZQmj3GcENuWpk2ACWWmO_
.chromewebstore.google.com	TRUE	/	FALSE	1820021421	_ga_KHZNC1Q6K0	GS2.1.s1785461378$o1$g0$t1785461420$j53$l0$h0
www.bing.com	FALSE	/	TRUE	1785573022	__Host-XY	CfDJ8A8rLfEh4ZdMhJ19YNJ4FtRm7NOCCjcvxP95-YiCudkazfcYLERPcdPsMSQm95SN3Zqz1xepDf5LAaxvT8v0pybQGFRU-1AuAi6j3boBbi25pk-e4SOI4uOX19X1CB1_PmO5Fl6R24z8vV2szAiCVwKYmGMm3gIob7ZpE2Ia3TnlA2Y2tmzWdbgLqS4vv717Y-sm6VlaFzE1ArwBvohOg5yYhy8ZmM3WJUrup2ijTahiF4vLjFDt3-w8oOb8KcA89A
.bing.com	TRUE	/	TRUE	1785468556	bm_sv	2387FB40E5705E0525342CE9B5F1E647~YAAQJdgsMUFhwa2fAQAABT3LtQDLd5ooThBY0vVcHleAw6J+pxu8w9Pows2LdhPo/ReJjmoXio1Mj1QHYOloj2zPgVXrtdqrMTDxkuSSDppreE1JrilM3quenTbkUPxqUY/PabWZj3HGoB6Y/zk3X7gouVZzdYeBjzz0cEnDTZDz98KOkfbv/4RxOBdHZgB1vDV2PD+GnmtcshdB9fEkixAcE7jVomxxYmV2mluHi709wFnVfdDWYH4oRtho5Q==~
www.bing.com	FALSE	/	TRUE	1785462322	.MSA.Auth.Nonce.CfDJ8A8rLfEh4ZdMhJ19YNJ4FtTxjLUnMfxnu0I6qUnHowWtFdfBM5zNJxdbQj6EPbOe_KVq6y3QHxYS0wjVFEyIv5SQXRoblaKV45dYETFb1iFtXfKm6IV2rcYXxcVFysGd9aj3Vi_btXkN6sc7WscG7-9seMwj4dhB676DNY5UFFXWeMbn6Ui0KvpBVWlSHuDDTScUmd522jLQksGjJTqltHbhLcdvKGM5xxr8Gwi3fU0uLRDY-sToXlPZBms0rh2mKTfGagJ3u5oRI0ypwWy2D9Q	N
www.bing.com	FALSE	/	TRUE	1785462322	.MSA.Auth.Correlation.W3zhlPuCnKBHpcm9cHHM"""

app = Client("main_session", api_id=API_ID, api_hash=API_HASH)

def ensure_cookies_file():
    with open(COOKIES_FILE, "w", encoding="utf-8") as f:
        f.write(YT_COOKIES_DATA.strip() + "\n")
def load_history():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                data["processed_ids"] = list(set(data.get("processed_ids", [])))
                return data
        except:
            pass
    return {"processed_ids": [], "last_scheduled_date": ""}

def save_history(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def clean_title(raw_text):
    if not raw_text:
        return "Audiobook Summary"
    text = re.sub(r"\.(mp3|m4a|ogg|wav|flac|aac)$", "", raw_text, flags=re.IGNORECASE)
    text = re.sub(r"^None\s*-\s*", "", text, flags=re.IGNORECASE)
    text = text.replace("_", " ").replace("-", " ")
    try:
        english_title = GoogleTranslator(source="auto", target="en").translate(text)
    except:
        english_title = text
    print(f"  [Title] Pura Naam: {text[:100]}")
    print(f"  [Title] English Version: {english_title[:100]}")
    english_title = re.sub(r"[\u0900-\u097F]+", " ", english_title)
    english_title = re.sub(r"[^A-Za-z0-9 ]+", " ", english_title)
    english_title = re.sub(r"\s+", " ", english_title).strip().title()
    if not english_title or len(english_title) < 3:
        english_title = "Audiobook Summary"
    print(f"  [Title] FINAL ONLY ENGLISH: {english_title[:60]}")
    return english_title[:60]

def clean_raw_for_rename(raw_text):
    if not raw_text:
        return "Audiobook"
    text = raw_text.strip()
    text = re.sub(r"\.(mp3|m4a|ogg|wav|flac|aac)$", "", text, flags=re.IGNORECASE)
    text = text.replace("_", " ").strip()
    unwanted = [
        "book summary", "hindi audiobook", "audiobook in hindi", "full audiobook",
        "hindi book summary", "book summary in hindi", "hindi me", "in hindi",
        "audiobook", "audio book", "full book", "complete book", "summary",
        "hindi", "urdu", "part 1", "part 2", "ep 1", "episode 1",
        "by author", "book", "novel", "story", "in urdu",
        "subscribe", "please subscribe", "like subscribe", "listen",
        "free", "download", "mp3", "m4a", "official", "new",
    ]
    changed = True
    while changed:
        changed = False
        low = text.lower().strip()
        for w in unwanted:
            if low.endswith(" " + w) or low.endswith("| " + w) or low.endswith(" - " + w) or low.endswith(" | " + w):
                text = text[:len(text) - len(w)].strip()
                text = re.sub(r"[\|\-–—:]+$", "", text).strip()
                changed = True
                break
            if low == w:
                text = ""
                changed = True
                break
        new_text = re.sub(r"[\|\-–—:,\s]+$", "", text).strip()
        if new_text != text:
            text = new_text
            changed = True
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 90:
        text = text[:90].rsplit(" ", 1)[0].strip()
    if not text or len(text) < 2:
        text = "Audiobook"
    print(f"  [Rename] Raw Title: {raw_text[:100]}")
    print(f"  [Rename] Last Unwanted Hatake: {text}")
    return text

async def mark_done(chat_id, msg_id, history):
    try:
        await app.send_reaction(chat_id, msg_id, "❤️")
        print(f"❤️ Lag gaya ID {msg_id} pe")
    except Exception as e:
        print(f"Reaction skip: {e}")
    if msg_id not in history["processed_ids"]:
        history["processed_ids"].append(msg_id)
        save_history(history)

# ================= BOT HELPERS - FIXED =================
def btn_text(btn):
    if isinstance(btn, str):
        return btn
    return getattr(btn, "text", "")

def btn_data(btn):
    if isinstance(btn, str):
        return None
    return getattr(btn, "callback_data", None)

def get_buttons_from_markup(markup):
    if markup is None:
        return [], None
    if isinstance(markup, InlineKeyboardMarkup):
        return markup.inline_keyboard, "inline"
    if isinstance(markup, ReplyKeyboardMarkup):
        return markup.keyboard, "reply"
    if hasattr(markup, "inline_keyboard"):
        return markup.inline_keyboard, "inline"
    if hasattr(markup, "keyboard"):
        return markup.keyboard, "reply"
    return [], None

def clean_title_for_bot(raw_text):
    if not raw_text:
        return "Audiobook"
    t = raw_text.strip()
    t = re.sub(r"\.(mp3|m4a|ogg|wav|flac|aac|opus)$", "", t, flags=re.IGNORECASE)
    t = t.replace("_", " ").replace("-", " ")
    t = re.sub(r"\s+", " ", t).strip()
    words = t.split()
    if len(words) > 8:
        words = words[:-4]
    elif len(words) > 5:
        words = words[:-2]
    t = " ".join(words).strip()
    t = re.sub(r"\s+[A-Za-z]$", "", t).strip()
    t = re.sub(r"\s+[A-Za-z0-9]{4,}$", "", t).strip() if len(t.split()) > 4 else t
    if not t or len(t) < 2:
        t = "Audiobook"
    print(f"  [Bot Title] Original: {raw_text[:100]}")
    print(f"  [Bot Title] Bhej raha hu: {t}")
    return t

async def click_cancel(bot_username, menu_msg):
    try:
        buttons, ktype = get_buttons_from_markup(menu_msg.reply_markup)
        for row in buttons:
            for btn in row:
                t = btn_text(btn).lower()
                if "cancel" in t or "❌" in btn_text(btn) or "stop" in t:
                    if ktype == "inline":
                        await menu_msg.click(btn_text(btn))
                    else:
                        await app.send_message(bot_username, btn_text(btn))
                    return True
        await app.send_message(bot_username, "/cancel")
        return True
    except Exception as e:
        print(f"Cancel fail {bot_username}: {e}")
        try:
            await app.send_message(bot_username, "/cancel")
        except:
            pass
        return False
def extract_core_book_query(raw_text):
    text = clean_title(raw_text).lower()
    junk = [
        "book summary in hindi", "book summary", "in hindi", "hindi me",
        "full audiobook", "audiobook in hindi", "audiobook", "audio book",
        "complete book", "summary"
    ]
    cleaned = text
    for j in junk:
        cleaned = re.sub(rf"\b{re.escape(j)}\b", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    words = [w for w in cleaned.split() if len(w) > 1 or w.isdigit()]
    if not words:
        words = [w for w in text.split() if len(w) > 1 or w.isdigit()]
    core = " ".join(words[:4]).strip()
    return core if core else "Audiobook"


# ================= RENAME CLICK - REPLY + INLINE DONO FIX =================
async def find_and_click_rename(menu_msg, bot_name):
    print(f"\n--- [{bot_name}] Rename Click - Fresh Menu leke ---")
    cur_msg = menu_msg
    try:
        fresh = await app.get_messages(bot_name, menu_msg.id)
        if fresh and fresh.reply_markup:
            print(f"Fresh Menu le liya - ID {fresh.id}")
            cur_msg = fresh
    except Exception as e:
        print(f"Fresh Menu fail: {e} - purane se try kar raha hu")

    buttons, ktype = get_buttons_from_markup(cur_msg.reply_markup)
    target_text = None
    target_btn = None
    try:
        for row in buttons:
            for btn in row:
                print(f"  Button: '{btn_text(btn)}' Type: {ktype}")
                if "rename" in btn_text(btn).lower() and "audio" in btn_text(btn).lower():
                    target_text = btn_text(btn)
                    target_btn = btn
                    break
            if target_text:
                break
        if not target_text:
            for row in buttons:
                for btn in row:
                    if "rename" in btn_text(btn).lower():
                        target_text = btn_text(btn)
                        target_btn = btn
                        break
                if target_text:
                    break
    except Exception as e:
        print(f"Button dhoondhne me error: {e}")
        return False

    if not target_text:
        print("❌ Rename Audio nahi mila")
        return False

    print(f"✅ Rename Audio mil gaya: {target_text} - Type: {ktype}")

    if ktype == "reply":
        try:
            await app.send_message(bot_name, target_text)
            print(f"✅ Reply Keyboard ko TEXT bhej diya: {target_text}")
            return True
        except Exception as e:
            print(f"Reply text fail: {e}")
            return False

    for attempt in range(3):
        try:
            async for m in app.get_chat_history(bot_name, limit=5):
                if m.reply_markup:
                    b, kt = get_buttons_from_markup(m.reply_markup)
                    for row in b:
                        for btn in row:
                            if btn_text(btn) == target_text:
                                cur_msg = m
                                target_btn = btn
                                break
            cb = btn_data(target_btn)
            if cb:
                await app.request_callback_answer(cur_msg.chat.id, cur_msg.id, cb)
                print(f"✅ Callback se Click ho gaya - Attempt {attempt+1}")
                return True
            await cur_msg.click(target_text)
            print(f"✅ Click ho gaya - Attempt {attempt+1}")
            return True
        except Exception as e:
            print(f"⚠️ Click fail Attempt {attempt+1}: {e}")
            await asyncio.sleep(2)
            try:
                fresh = await app.get_messages(bot_name, menu_msg.id)
                if fresh and fresh.reply_markup:
                    cur_msg = fresh
                    print("Fresh Menu mil gaya, phir click kar raha hu...")
                    continue
            except Exception as e2:
                print(f"Fresh Menu retry fail: {e2}")
            await asyncio.sleep(1)

    print("Click ka jawab timeout hua, bot ka message check kar raha hu...")
    await asyncio.sleep(2)
    try:
        async for m in app.get_chat_history(bot_name, limit=3):
            if not m.outgoing:
                txt = (m.text or m.caption or "").lower()
                if "send me the name" in txt or "new name" in txt:
                    print(f"✅ Bot ne naam maang liya, matlab Click HO GAYA tha! Bot bola: {m.text[:100]}")
                    return True
    except Exception as e:
        print(f"Bot check fail: {e}")
    print("❌ 3 baar try karke bhi Click nahi hua")
    return False
# ================= MAIN PROCESS =================
async def process_one_file(middle_id, target_msg, clean_name, history, raw_title_full=""):
    print(f"\n========== Processing GROUP 3 ID {target_msg.id}: {clean_name} ==========")
    print(f"Link: https://t.me/c/4292572400/{target_msg.id}")
    if target_msg.id in history["processed_ids"]:
        print("SKIP - Already done")
        return "SKIP"

    print("[STEP 1] Audio DONO Bot ko bhej raha hu...")
    sent_to = {}
    for bot in CONVERTER_BOTS:
        try:
            await app.get_chat(bot)
        except:
            pass
        try:
            fwd = await app.forward_messages(chat_id=bot, from_chat_id=middle_id, message_ids=target_msg.id)
            sent_to[bot] = fwd.id
            print(f"Audio {bot} ko mil gayi, ID {fwd.id}")
        except PeerIdInvalid:
            fwd = await app.copy_message(chat_id=bot, from_chat_id=middle_id, message_id=target_msg.id)
            sent_to[bot] = fwd.id
            print(f"Audio {bot} ko Copy se mil gayi")
        except Exception as e:
            print(f"Audio {bot} ko fail: {e}")
        await asyncio.sleep(1)

    if not sent_to:
        return None

    print("\n[STEP 2] Audio ke baad Menu ka wait - Rename ABHI nahi, sirf SAVE...")
    active_bot = None
    active_menu_msg = None
    other_bot_menu = {}
    for attempt in range(20):
        await asyncio.sleep(3)
        for bot in CONVERTER_BOTS:
            if bot not in sent_to:
                continue
            async for msg in app.get_chat_history(bot, limit=5):
                if msg.id > sent_to[bot] and not msg.outgoing:
                    txt = (msg.text or msg.caption or "").lower()
                    if any(w in txt for w in ["overload", "busy", "try again later", "server busy", "too many"]):
                        print(f"[{bot}] OVERLOAD: {msg.text[:100]}")
                        continue
                    if msg.reply_markup:
                        buttons, ktype = get_buttons_from_markup(msg.reply_markup)
                        if buttons:
                            if bot not in other_bot_menu:
                                print(f"[{bot}] MENU AA GAYA! (Audio wala) Type: {ktype}")
                                other_bot_menu[bot] = msg
                                if not active_bot:
                                    active_bot = bot
                                    active_menu_msg = msg
                                    print(f"🏆 ACTIVE BOT: {active_bot} - Menu SAVE kar liya")
        if active_bot and attempt >= 3:
            break
        if not active_bot:
            print(f"Menu nahi aaya try {attempt+1}/20...")

    if not active_bot:
        print("Dono me Menu nahi aaya")
        return None

    for bot, menu_msg in other_bot_menu.items():
        if bot != active_bot:
            print(f"\n[STEP 3] Dono me Menu aa gaya! {bot} ko CANCEL kar raha hu")
            await click_cancel(bot, menu_msg)
            await asyncio.sleep(2)

    print(f"\n✅ FINAL ACTIVE BOT: {active_bot} - Menu SAVE hai ID {active_menu_msg.id}")

    cancel_bot = next((b for b in other_bot_menu.keys() if b != active_bot), None)
    print(f"\n[STEP 5] YouTube FULL HD -> {cancel_bot or 'Extractor'} -> {active_bot}...", flush=True)
    ensure_cookies_file()
    os.makedirs(THUMB_DIR, exist_ok=True)
    core_book = extract_core_book_query(raw_title_full if raw_title_full else clean_name)
    search_query = f"ytsearch5:{core_book} audiobook"
    print(f"Search Query: {search_query}", flush=True)

    video_url = None
    vid_id = None
    try:
        search_cmd = [
            "yt-dlp", "--cookies", COOKIES_FILE, "--flat-playlist", "--dump-json",
            "--no-warnings", "--extractor-args", "youtube:player_client=android,web", search_query
        ]
        proc = await asyncio.create_subprocess_exec(
            *search_cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        stdout, _ = await proc.communicate()

        entries = []
        for line in stdout.decode("utf-8", errors="ignore").splitlines():
            if line.strip():
                try:
                    entries.append(json.loads(line))
                except Exception:
                    pass

        if entries:
            book_tokens = [w.lower() for w in core_book.split() if len(w) >= 2]
            audiobook_keywords = ["audiobook", "audio book", "book summary", "books", "summary", "reads", "kitab", "kahani"]

            def match_score(item):
                vt = (item.get("title") or "").lower()
                ch = (item.get("channel") or item.get("uploader") or "").lower()
                token_hits = sum(1 for tok in book_tokens if tok in vt)
                ch_match = 1 if any(k in ch for k in audiobook_keywords) else 0
                vt_match = 1 if any(k in vt for k in audiobook_keywords) else 0
                return (token_hits * 10) + (ch_match * 3) + (vt_match * 2)

            chosen = sorted(entries, key=match_score, reverse=True)[0]
            vid_id = chosen.get("id")
            if vid_id:
                video_url = f"https://www.youtube.com/watch?v={vid_id}"
            print(f"✅ Selected: {chosen.get('title', 'Unknown')} | {video_url}", flush=True)
    except Exception as e:
        print(f"❌ Search error: {repr(e)}", flush=True)
        return None

    if not video_url:
        print("❌ Video URL nahi mila", flush=True)
        return None

    thumb_bot = "@youtube_thumbnail_download_bot"
    try:
        await asyncio.wait_for(app.get_chat(thumb_bot), timeout=10)
    except Exception:
        pass

    sent_link = await app.send_message(thumb_bot, video_url)

    btn_msg = None
    for _ in range(10):
        await asyncio.sleep(2)
        try:
            async for m in app.get_chat_history(thumb_bot, limit=4):
                if m.id > sent_link.id and not m.outgoing and (m.reply_markup or m.photo or m.document):
                    btn_msg = m
                    break
        except Exception:
            pass
        if btn_msg:
            break

    if not btn_msg:
        print("❌ Thumbnail bot se response nahi aaya", flush=True)
        return None

    if btn_msg.reply_markup:
        buttons, ktype = get_buttons_from_markup(btn_msg.reply_markup)
        target_btn = None
        for row in buttons:
            for btn in row:
                low = btn_text(btn).lower()
                if "full hd" in low or "fullhd" in low or "1080" in low or "hd" in low:
                    target_btn = btn
                    break
            if target_btn:
                break
        if target_btn:
            try:
                if ktype == "inline" and btn_data(target_btn):
                    await asyncio.wait_for(
                        app.request_callback_answer(btn_msg.chat.id, btn_msg.id, btn_data(target_btn)),
                        timeout=15
                    )
                elif ktype == "inline":
                    await asyncio.wait_for(btn_msg.click(btn_text(target_btn)), timeout=15)
                else:
                    await asyncio.wait_for(app.send_message(thumb_bot, btn_text(target_btn)), timeout=15)
            except Exception as e:
                print(f"⚠️ FULL HD click note: {repr(e)}", flush=True)

    hd_msg = None
    for _ in range(12):
        await asyncio.sleep(2)
        try:
            async for m in app.get_chat_history(thumb_bot, limit=4):
                if m.id > btn_msg.id and not m.outgoing and (m.photo or m.document):
                    hd_msg = m
                    break
        except Exception:
            pass
        if hd_msg:
            break

    if not hd_msg:
        print("❌ FULL HD JPG nahi aayi", flush=True)
        return None

    # Local me download karke rakhein taaki forward timeout aaye to file safe rahe
    local_hd_path = None
    try:
        local_hd_path = await asyncio.wait_for(
            app.download_media(hd_msg, file_name=os.path.join(THUMB_DIR, f"{vid_id or 'thumb'}_fullhd.jpg")),
            timeout=25
        )
    except Exception:
        local_hd_path = None

    final_media_chat = thumb_bot
    final_media_msg = hd_msg
    extracted_local_path = None

    # Cancel karne wale bot me JPG forward/send karke 'Thumbnail Extractor' dabana
    if cancel_bot:
        print(f"📤 FULL HD JPG bhej raha hu {cancel_bot} ko...", flush=True)
        ext_sent_msg = None
        try:
            fwd_res = await asyncio.wait_for(
                app.forward_messages(cancel_bot, thumb_bot, hd_msg.id),
                timeout=20
            )
            ext_sent_msg = fwd_res[0] if isinstance(fwd_res, list) else fwd_res
        except Exception as fwd_err:
            print(f"⚠️ Forward timeout/note ({cancel_bot}): {repr(fwd_err)}, local photo se try...", flush=True)
            if local_hd_path and os.path.exists(local_hd_path):
                try:
                    ext_sent_msg = await asyncio.wait_for(
                        app.send_photo(chat_id=cancel_bot, photo=local_hd_path),
                        timeout=25
                    )
                except Exception as p_err:
                    print(f"⚠️ {cancel_bot} photo note: {repr(p_err)}", flush=True)

        if ext_sent_msg:
            ext_menu = None
            for _ in range(10):
                await asyncio.sleep(2)
                try:
                    async for m in app.get_chat_history(cancel_bot, limit=5):
                        if m.id > ext_sent_msg.id and not m.outgoing and m.reply_markup:
                            ext_menu = m
                            break
                except Exception:
                    pass
                if ext_menu:
                    break

            if ext_menu and ext_menu.reply_markup:
                buttons, ktype = get_buttons_from_markup(ext_menu.reply_markup)
                extractor_btn = None
                for row in buttons:
                    for btn in row:
                        if "thumbnail extractor" in btn_text(btn).lower() or "extractor" in btn_text(btn).lower():
                            extractor_btn = btn
                            break
                    if extractor_btn:
                        break
                if not extractor_btn:
                    extractor_btn = next((btn for row in buttons for btn in row if btn_text(btn).strip()), None)

                if extractor_btn:
                    b_label = btn_text(extractor_btn)
                    print(f"🖱️ '{b_label}' dabaa raha hu {cancel_bot} me...", flush=True)
                    try:
                        if ktype == "inline" and btn_data(extractor_btn):
                            await asyncio.wait_for(
                                app.request_callback_answer(ext_menu.chat.id, ext_menu.id, btn_data(extractor_btn)),
                                timeout=15
                            )
                        elif ktype == "inline":
                            await asyncio.wait_for(ext_menu.click(b_label), timeout=15)
                        else:
                            await asyncio.wait_for(app.send_message(cancel_bot, b_label), timeout=15)
                    except Exception as clk_err:
                        print(f"⚠️ Extractor click note: {repr(clk_err)}", flush=True)

                for _ in range(10):
                    await asyncio.sleep(2)
                    try:
                        async for m in app.get_chat_history(cancel_bot, limit=5):
                            if m.id > ext_menu.id and not m.outgoing and (m.photo or m.document):
                                final_media_chat = cancel_bot
                                final_media_msg = m
                                print(f"✅ Extracted image mil gayi {cancel_bot} se, ID {m.id}", flush=True)
                                try:
                                    extracted_local_path = await asyncio.wait_for(
                                        app.download_media(m, file_name=os.path.join(THUMB_DIR, f"{vid_id or 'thumb'}_ext.jpg")),
                                        timeout=20
                                    )
                                except Exception:
                                    pass
                                break
                    except Exception:
                        pass
                    if final_media_chat == cancel_bot:
                        break

    # Audio process wale bot (active_bot) ko image forward/send karna
    print(f"📤 Thumbnail bhej raha hu {active_bot} ko...", flush=True)
    sent_active_msg = None
    try:
        fwd_act = await asyncio.wait_for(
            app.forward_messages(active_bot, final_media_chat, final_media_msg.id),
            timeout=20
        )
        sent_active_msg = fwd_act[0] if isinstance(fwd_act, list) else fwd_act
        print(f"✅ Thumbnail forward kar diya {active_bot} ko!", flush=True)
    except Exception as act_fwd_err:
        print(f"⚠️ Forward note ({active_bot}): {repr(act_fwd_err)}, direct image try kar raha hu...", flush=True)
        fallback_img = extracted_local_path or local_hd_path
        if fallback_img and os.path.exists(fallback_img):
            try:
                sent_active_msg = await asyncio.wait_for(
                    app.send_photo(chat_id=active_bot, photo=fallback_img),
                    timeout=25
                )
                print(f"✅ Thumbnail photo bhej di {active_bot} ko!", flush=True)
            except Exception:
                sent_active_msg = await asyncio.wait_for(
                    app.send_document(chat_id=active_bot, document=fallback_img),
                    timeout=25
                )
                print(f"✅ Thumbnail document bhej diya {active_bot} ko!", flush=True)
        else:
            await app.copy_message(active_bot, final_media_chat, final_media_msg.id)
            print(f"✅ Thumbnail copy kar diya {active_bot} ko!", flush=True)

    # 'Thumbnail saved' message ka wait
    for _ in range(10):
        await asyncio.sleep(2)
        try:
            async for m in app.get_chat_history(active_bot, limit=4):
                if (not sent_active_msg or m.id > sent_active_msg.id) and not m.outgoing and (m.text or m.caption):
                    r_txt = (m.text or m.caption).strip()
                    print(f"📩 Bot Reply: {r_txt[:150]}", flush=True)
                    break
        except Exception:
            pass

    for f_path in {local_hd_path, extracted_local_path}:
        if f_path and os.path.exists(f_path):
            try:
                os.remove(f_path)
            except Exception:
                pass
    await asyncio.sleep(2)


    print(f"\n[STEP 6] Usi PURANE Menu (ID {active_menu_msg.id}) pe Rename Audio click...")
    clicked = await find_and_click_rename(active_menu_msg, active_bot)
    if not clicked:
        print("Purane Menu pe nahi hua, bot ne naam manga hai kya ye check kar raha hu...")
        try:
            async for msg in app.get_chat_history(active_bot, limit=3):
                if not msg.outgoing:
                    txt = (msg.text or msg.caption or "").lower()
                    if "send me the name" in txt or "new name" in txt:
                        print("✅ Bot ne naam maang liya hai, Click pehle hi ho gaya tha!")
                        clicked = True
                        break
            if not clicked:
                async for msg in app.get_chat_history(active_bot, limit=5):
                    if msg.reply_markup:
                        if isinstance(msg.reply_markup, InlineKeyboardMarkup):
                            clicked = await find_and_click_rename(msg, active_bot)
                            if clicked:
                                break
        except Exception as e:
            print(f"Fresh check fail: {e}")
        if not clicked:
            print("❌ Rename click nahi hua")
            return None

    print("✅ Rename Audio click ho gaya")
    print("Bot ke 'Send New Name' wale message ka wait kar raha hu (5 sec)...")
    await asyncio.sleep(5)

    bot_asked = False
    try:
        async for msg in app.get_chat_history(active_bot, limit=3):
            if not msg.outgoing:
                txt = (msg.text or msg.caption or "").lower()
                print(f"Bot bola: {(msg.text or '')[:150]}")
                if any(w in txt for w in ["new name", "send", "rename", "naam", "name"]):
                    bot_asked = True
                    break
    except Exception as e:
        print(f"Bot message check fail: {e}")
    if not bot_asked:
        print("Bot ne abhi tak naam nahi manga, 5 sec aur wait...")
        await asyncio.sleep(5)

    print("Bot ke 'Send me the Name...' wale message ka wait...")
    for _ in range(4):
        await asyncio.sleep(2)
        try:
            async for m in app.get_chat_history(active_bot, limit=2):
                if not m.outgoing and "send me the name" in (m.text or "").lower():
                    print(f"✅ Bot bola: {m.text[:120]}")
                    break
        except:
            pass
    rename_title = clean_title_for_bot(raw_title_full if raw_title_full else clean_name)
    rename_title_with_ext = rename_title + ".mp3"
    print(f"📤 TITLE bhej raha hu bot ko: {rename_title_with_ext}")
    rename_title = rename_title_with_ext
    try:
        name_msg = await app.send_message(active_bot, rename_title)
    except Exception as e:
        print(f"Rename title bhejne me fail: {e}")
        return None

    print("13 sec wait converted audio ke liye...")
    await asyncio.sleep(13)
    for _ in range(30):
        try:
            async for msg in app.get_chat_history(active_bot, limit=5):
                if msg.id > name_msg.id and not msg.outgoing:
                    if msg.audio or msg.document or msg.video:
                        print(f"Converted file mil gayi! ID {msg.id} from {active_bot}")
                        return (msg, active_bot)
                    txt = (msg.text or msg.caption or "").lower()
                    if msg.text:
                        print(f"Bot bola: {msg.text[:100]}")
                    if any(w in txt for w in ["overload", "busy", "error", "failed", "invalid", "try again"]):
                        print(f"❌ Bot Fail bola: {msg.text}")
                        print("Ek baar phir Raw Title bhej raha hu...")
                        try:
                            name_msg = await app.send_message(active_bot, rename_title)
                        except Exception as e:
                            print(f"Retry fail: {e}")
                        await asyncio.sleep(10)
                        break
        except Exception as e:
            print(f"History check fail: {e}")
        await asyncio.sleep(3)
    print("Converted file nahi aayi")
    return None

async def daily_job():
    print(f"Starting MAIN job at {datetime.now()}")
    print(f"=== LINK MODE - SIRF ID {START_MSG_ID} - https://t.me/c/4292572400/{START_MSG_ID} ===")
    ensure_cookies_file()
    history = load_history()
    print(f"History me {len(history['processed_ids'])} files")

    async with app:
        middle_id = MIDDLE_GROUP_ID
        print(f"Group 3 ID FIXED = {middle_id}")
        try:
            chat = await app.get_chat(middle_id)
            print(f"VERIFIED: Chat Title = '{chat.title}' | ID = {chat.id}")
            if chat.id != -1004292572400:
                print("❌ GALAT GROUP! Ruk raha hu")
                return
            print(f"✅ SAHI GROUP 3 PAKDA GAYA: {chat.title}")
        except Exception as e:
            print(f"Group 3 peer fail: {e}")
            return

        print(f"\n>>> LINK PAKAD RAHA HU: https://t.me/c/4292572400/{START_MSG_ID}")
        try:
            target_msg = await app.get_messages(middle_id, START_MSG_ID)
        except Exception as e:
            print(f"ID {START_MSG_ID} nahi mili: {e}")
            return

        if not target_msg or target_msg.empty:
            print(f"ID {START_MSG_ID} pe koi message nahi hai - Kal isko {START_MSG_ID+1} karke chalana")
            return

        print(f"ID {START_MSG_ID} pe mila: Type={'audio' if target_msg.audio else 'document' if target_msg.document else 'other'}")
        print(f"Caption: {(target_msg.caption or '')[:100]}")

        if not (target_msg.audio or target_msg.document):
            print(f"⚠️ ID {START_MSG_ID} audio nahi hai! Kal {START_MSG_ID+1} karna")
            return

        if target_msg.id in history["processed_ids"]:
            print(f"ID {START_MSG_ID} pehle se ho chuki hai - Kal {START_MSG_ID+1} kar de")
            return

        title = ""
        if target_msg.audio:
            title = target_msg.audio.title or target_msg.audio.file_name or ""
        elif target_msg.document:
            title = target_msg.document.file_name or ""
        combined = f"{title} {target_msg.caption or ''}".strip()
        print(f"Raw Title Full: {combined}")

        clean_name = clean_title(combined)
        print(f"\n>>> AAJ KI EK FILE: GROUP 3 ID {START_MSG_ID} - https://t.me/c/4292572400/{START_MSG_ID}")
        print(f"Cover Title (English): {clean_name}")
        print(f"Rename Title (Raw + Last Unwanted Hatake): {clean_raw_for_rename(combined)}")

        result = await process_one_file(middle_id, target_msg, clean_name, history, raw_title_full=combined)
        if result == "SKIP" or not result:
            print(f"Failed ID {START_MSG_ID}")
            return

        converted_msg, active_bot = result

        # --- FIXED DATE LOGIC: ID 773 = 16 Dec 2026 12:10 AM, uske baad +1 din ---
        last_str = history.get("last_scheduled_date", "")
        if START_MSG_ID == 773:
            schedule_dt = datetime(2026, 12, 16, 0, 10, 0)
        elif last_str:
            try:
                last = datetime.strptime(last_str, "%Y-%m-%d")
                if last < datetime(2026, 12, 16):
                    schedule_dt = datetime(2026, 12, 16, 0, 10, 0)
                else:
                    schedule_dt = (last + timedelta(days=1)).replace(hour=0, minute=10, second=0, microsecond=0)
            except:
                schedule_dt = datetime(2026, 12, 16, 0, 10, 0)
        else:
            schedule_dt = datetime(2026, 12, 16, 0, 10, 0)

        sender_clean = clean_title(combined)

        print(f"Sender Name Clean: {sender_clean}")
        print(f"Scheduling {sender_clean} for {schedule_dt} to @Audiobooks728 from {active_bot}")
        await app.copy_message(
            chat_id=TARGET_CHANNEL,
            from_chat_id=active_bot,
            message_id=converted_msg.id,
            caption=sender_clean,
            schedule_date=schedule_dt
        )

        history["last_scheduled_date"] = schedule_dt.strftime("%Y-%m-%d")
        await mark_done(middle_id, target_msg.id, history)
        print(f"✅ DONE! ID {START_MSG_ID} ho gayi - Scheduled for {schedule_dt}")
        print(f"👉 KAL KE LIYE: nano 150.py me START_MSG_ID = {START_MSG_ID} ko {START_MSG_ID+1} kar dena")

async def main():
    await daily_job()
    print("Ek file ho gayi, ab ruk gaya. Kal ID badha ke phir chalana.")
    while True:
        await asyncio.sleep(3600)

if __name__ == "__main__":
    asyncio.run(main())
