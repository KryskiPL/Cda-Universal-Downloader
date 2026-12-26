__author__ = "KryskiPL"
__version__ = "2.0.7"
__license__ = "GNU GPL v3.0"

import os
import sys
import io
import json
import html
import struct
import ctypes
if os.name == 'nt':
    from ctypes import wintypes
import shutil
import tempfile
import http.cookiejar
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
from tkinterdnd2 import TkinterDnD, DND_TEXT
import yt_dlp
import threading
import queue
import time
from pathlib import Path
import urllib.request
from urllib.parse import urljoin, urlparse, parse_qs, urlencode
import re
import subprocess
import base64

if os.name == 'nt':
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("KryskiPL.CdaUniversalAdvancedDownloader.2.0.7")
    except Exception:
        pass

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

DOMAIN_TARGET = base64.b64decode(b'cHJvamVjdHMtc2VrYWkucGw=').decode('utf-8')
PREFIX_TARGET = base64.b64decode(b'U2VrYWkgUGxheWVyIC0=').decode('utf-8')
FALLBACK_TITLE = base64.b64decode(b'VmlkZW8=').decode('utf-8')

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)

MOBILE_USER_AGENT = (
    "Mozilla/5.0 (Linux; Android 13; Pixel 7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Mobile Safari/537.36"
)

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    HAS_SELENIUM = True
except ImportError:
    HAS_SELENIUM = False

try:
    from Cryptodome.Cipher import AES as MegaAES
    HAS_MEGA_CRYPTO = "pycryptodome"
except ImportError:
    try:
        from Crypto.Cipher import AES as MegaAES
        HAS_MEGA_CRYPTO = "pycryptodome"
    except ImportError:
        try:
            from cryptography.hazmat.primitives.ciphers import (
                Cipher as CryptoCipher,
                algorithms as CryptoAlgorithms,
                modes as CryptoModes,
            )
            HAS_MEGA_CRYPTO = "cryptography"
        except ImportError:
            HAS_MEGA_CRYPTO = "builtin"

# Wbudowana implementacja AES-128 (CBC + CTR) dla Mega.nz bez zewnętrznych bibliotek
_AES_SBOX = (
    0x63, 0x7c, 0x77, 0x7b, 0xf2, 0x6b, 0x6f, 0xc5, 0x30, 0x01, 0x67, 0x2b, 0xfe, 0xd7, 0xab, 0x76,
    0xca, 0x82, 0xc9, 0x7d, 0xfa, 0x59, 0x47, 0xf0, 0xad, 0xd4, 0xa2, 0xaf, 0x9c, 0xa4, 0x72, 0xc0,
    0xb7, 0xfd, 0x93, 0x26, 0x36, 0x3f, 0xf7, 0xcc, 0x34, 0xa5, 0xe5, 0xf1, 0x71, 0xd8, 0x31, 0x15,
    0x04, 0xc7, 0x23, 0xc3, 0x18, 0x96, 0x05, 0x9a, 0x07, 0x12, 0x80, 0xe2, 0xeb, 0x27, 0xb2, 0x75,
    0x09, 0x83, 0x2c, 0x1a, 0x1b, 0x6e, 0x5a, 0xa0, 0x52, 0x3b, 0xd6, 0xb3, 0x29, 0xe3, 0x2f, 0x84,
    0x53, 0xd1, 0x00, 0xed, 0x20, 0xfc, 0xb1, 0x5b, 0x6a, 0xcb, 0xbe, 0x39, 0x4a, 0x4c, 0x58, 0xcf,
    0xd0, 0xef, 0xaa, 0xfb, 0x43, 0x4d, 0x33, 0x85, 0x45, 0xf9, 0x02, 0x7f, 0x50, 0x3c, 0x9f, 0xa8,
    0x51, 0xa3, 0x40, 0x8f, 0x92, 0x9d, 0x38, 0xf5, 0xbc, 0xb6, 0xda, 0x21, 0x10, 0xff, 0xf3, 0xd2,
    0xcd, 0x0c, 0x13, 0xec, 0x5f, 0x97, 0x44, 0x17, 0xc4, 0xa7, 0x7e, 0x3d, 0x64, 0x5d, 0x19, 0x73,
    0x60, 0x81, 0x4f, 0xdc, 0x22, 0x2a, 0x90, 0x88, 0x46, 0xee, 0xb8, 0x14, 0xde, 0x5e, 0x0b, 0xdb,
    0xe0, 0x32, 0x3a, 0x0a, 0x49, 0x06, 0x24, 0x5c, 0xc2, 0xd3, 0xac, 0x62, 0x91, 0x95, 0xe4, 0x79,
    0xe7, 0xc8, 0x37, 0x6d, 0x8d, 0xd5, 0x4e, 0xa9, 0x6c, 0x56, 0xf4, 0xea, 0x65, 0x7a, 0xae, 0x08,
    0xba, 0x78, 0x25, 0x2e, 0x1c, 0xa6, 0xb4, 0xc6, 0xe8, 0xdd, 0x74, 0x1f, 0x4b, 0xbd, 0x8b, 0x8a,
    0x70, 0x3e, 0xb5, 0x66, 0x48, 0x03, 0xf6, 0x0e, 0x61, 0x35, 0x57, 0xb9, 0x86, 0xc1, 0x1d, 0x9e,
    0xe1, 0xf8, 0x98, 0x11, 0x69, 0xd9, 0x8e, 0x94, 0x9b, 0x1e, 0x87, 0xe9, 0xce, 0x55, 0x28, 0xdf,
    0x8c, 0xa1, 0x89, 0x0d, 0xbf, 0xe6, 0x42, 0x68, 0x41, 0x99, 0x2d, 0x0f, 0xb0, 0x54, 0xbb, 0x16,
)

_AES_INV_SBOX = [0] * 256
for _idx_sb, _val_sb in enumerate(_AES_SBOX):
    _AES_INV_SBOX[_val_sb] = _idx_sb
_AES_INV_SBOX = tuple(_AES_INV_SBOX)

_AES_RCON = (0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1b, 0x36)

def _aes_xtime(a):
    return ((a << 1) ^ 0x1b) & 0xff if (a & 0x80) else (a << 1)

def _aes_gmul(a, b):
    p = 0
    for _ in range(8):
        if b & 1:
            p ^= a
        hi = a & 0x80
        a = (a << 1) & 0xff
        if hi:
            a ^= 0x1b
        b >>= 1
    return p

_AES_T0 = [0] * 256
_AES_T1 = [0] * 256
_AES_T2 = [0] * 256
_AES_T3 = [0] * 256
for _i in range(256):
    _s = _AES_SBOX[_i]
    _s2 = _aes_xtime(_s)
    _s3 = _s2 ^ _s
    _AES_T0[_i] = (_s2 << 24) | (_s << 16) | (_s << 8) | _s3
    _AES_T1[_i] = (_s3 << 24) | (_s2 << 16) | (_s << 8) | _s
    _AES_T2[_i] = (_s << 24) | (_s3 << 16) | (_s2 << 8) | _s
    _AES_T3[_i] = (_s << 24) | (_s << 16) | (_s3 << 8) | _s2

class PurePythonAES128:
    def __init__(self, key):
        w = list(struct.unpack(">4I", key[:16]))
        sbox = _AES_SBOX
        for i in range(4, 44):
            temp = w[i - 1]
            if i % 4 == 0:
                temp = ((temp << 8) & 0xffffffff) | (temp >> 24)
                temp = (
                    (sbox[temp >> 24] << 24)
                    | (sbox[(temp >> 16) & 0xff] << 16)
                    | (sbox[(temp >> 8) & 0xff] << 8)
                    | sbox[temp & 0xff]
                )
                temp ^= (_AES_RCON[i // 4] << 24)
            w.append(w[i - 4] ^ temp)
        self.rk = w

    def encrypt_block(self, block):
        rk = self.rk
        t0, t1, t2, t3 = _AES_T0, _AES_T1, _AES_T2, _AES_T3
        sbox = _AES_SBOX

        w0, w1, w2, w3 = struct.unpack(">4I", block)
        w0 ^= rk[0]
        w1 ^= rk[1]
        w2 ^= rk[2]
        w3 ^= rk[3]

        for r in range(1, 10):
            base = r * 4
            n0 = t0[w0 >> 24] ^ t1[(w1 >> 16) & 0xff] ^ t2[(w2 >> 8) & 0xff] ^ t3[w3 & 0xff] ^ rk[base]
            n1 = t0[w1 >> 24] ^ t1[(w2 >> 16) & 0xff] ^ t2[(w3 >> 8) & 0xff] ^ t3[w0 & 0xff] ^ rk[base + 1]
            n2 = t0[w2 >> 24] ^ t1[(w3 >> 16) & 0xff] ^ t2[(w0 >> 8) & 0xff] ^ t3[w1 & 0xff] ^ rk[base + 2]
            n3 = t0[w3 >> 24] ^ t1[(w0 >> 16) & 0xff] ^ t2[(w1 >> 8) & 0xff] ^ t3[w2 & 0xff] ^ rk[base + 3]
            w0, w1, w2, w3 = n0, n1, n2, n3

        o0 = ((sbox[w0 >> 24] << 24) | (sbox[(w1 >> 16) & 0xff] << 16) | (sbox[(w2 >> 8) & 0xff] << 8) | sbox[w3 & 0xff]) ^ rk[40]
        o1 = ((sbox[w1 >> 24] << 24) | (sbox[(w2 >> 16) & 0xff] << 16) | (sbox[(w3 >> 8) & 0xff] << 8) | sbox[w0 & 0xff]) ^ rk[41]
        o2 = ((sbox[w2 >> 24] << 24) | (sbox[(w3 >> 16) & 0xff] << 16) | (sbox[(w0 >> 8) & 0xff] << 8) | sbox[w1 & 0xff]) ^ rk[42]
        o3 = ((sbox[w3 >> 24] << 24) | (sbox[(w0 >> 16) & 0xff] << 16) | (sbox[(w1 >> 8) & 0xff] << 8) | sbox[w2 & 0xff]) ^ rk[43]
        return struct.pack(">4I", o0, o1, o2, o3)

    def decrypt_block(self, block):
        inv_sbox = _AES_INV_SBOX
        state = list(block)
        for r in range(10, 0, -1):
            rk_bytes = struct.pack(">4I", *self.rk[r * 4:(r + 1) * 4])
            for i in range(16):
                state[i] ^= rk_bytes[i]
            if r < 10:
                for c in range(0, 16, 4):
                    s0, s1, s2, s3 = state[c], state[c + 1], state[c + 2], state[c + 3]
                    state[c] = _aes_gmul(s0, 14) ^ _aes_gmul(s1, 11) ^ _aes_gmul(s2, 13) ^ _aes_gmul(s3, 9)
                    state[c + 1] = _aes_gmul(s0, 9) ^ _aes_gmul(s1, 14) ^ _aes_gmul(s2, 11) ^ _aes_gmul(s3, 13)
                    state[c + 2] = _aes_gmul(s0, 13) ^ _aes_gmul(s1, 9) ^ _aes_gmul(s2, 14) ^ _aes_gmul(s3, 11)
                    state[c + 3] = _aes_gmul(s0, 11) ^ _aes_gmul(s1, 13) ^ _aes_gmul(s2, 9) ^ _aes_gmul(s3, 14)
            state = [
                state[0], state[13], state[10], state[7],
                state[4], state[1], state[14], state[11],
                state[8], state[5], state[2], state[15],
                state[12], state[9], state[6], state[3],
            ]
            state = [inv_sbox[b] for b in state]
        rk0 = struct.pack(">4I", *self.rk[0:4])
        return bytes(state[i] ^ rk0[i] for i in range(16))

    def decrypt_cbc(self, data, iv=b'\x00' * 16):
        out = bytearray()
        prev = iv
        for i in range(0, len(data), 16):
            blk = data[i:i + 16]
            if len(blk) < 16:
                blk = blk.ljust(16, b'\x00')
            dec = self.decrypt_block(blk)
            out.extend(bytes(a ^ b for a, b in zip(dec, prev)))
            prev = blk
        return bytes(out)

class PurePythonMegaCTR:
    def __init__(self, key, nonce):
        self.aes = PurePythonAES128(key)
        self.nonce = nonce[:8]
        self.counter = 0
        self.buf = bytearray()

    def decrypt(self, data):
        n = len(data)
        if n == 0:
            return b""
        while len(self.buf) < n:
            iv = struct.pack(">8sQ", self.nonce, self.counter)
            self.counter += 1
            self.buf.extend(self.aes.encrypt_block(iv))
        ks = bytes(self.buf[:n])
        del self.buf[:n]
        xored = int.from_bytes(data, "big") ^ int.from_bytes(ks, "big")
        return xored.to_bytes(n, "big")

class AnulowanoPrzezUzytkownika(Exception):
    pass

class WstrzymanoPrzezUzytkownika(Exception):
    pass

class PominietoPrzezUzytkownika(Exception):
    pass

class YtdlpLogger:
    def __init__(self):
        self.errors = []

    def debug(self, msg):
        pass

    def warning(self, msg):
        pass

    def error(self, msg):
        clean = re.sub(r'^ERROR:\s*', '', str(msg)).strip()
        if clean:
            self.errors.append(clean)

    def last_error(self):
        return self.errors[-1] if self.errors else ""

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    pelna = os.path.join(base_path, relative_path)
    if os.path.exists(pelna):
        return pelna
    return os.path.join(os.path.abspath("."), relative_path)

_referencje_ikon = []
_ikona_photo_cache = None

def _pobierz_ikone_photo():
    global _ikona_photo_cache
    if _ikona_photo_cache is not None:
        return _ikona_photo_cache
    sciezka_png = resource_path("ikona.png")
    if os.path.exists(sciezka_png):
        if HAS_PIL:
            pil_img = Image.open(sciezka_png).convert("RGBA")
            _ikona_photo_cache = ImageTk.PhotoImage(pil_img)
        else:
            _ikona_photo_cache = tk.PhotoImage(file=sciezka_png)
        _referencje_ikon.append(_ikona_photo_cache)
    return _ikona_photo_cache

def ustaw_ikone_okna(win, globalnie=False):
    def _aplikuj():
        try:
            if not win.winfo_exists():
                return
            img_ico = _pobierz_ikone_photo()
            if img_ico is not None:
                win.iconphoto(bool(globalnie), img_ico)
        except Exception:
            pass

    _aplikuj()
    try:
        win.after(220, _aplikuj)
    except Exception:
        pass

def pobierz_bazowy_katalog_temp():
    baza = os.path.join(tempfile.gettempdir(), "CdaUniversalDownloader_temp")
    os.makedirs(baza, exist_ok=True)
    return baza

def pobierz_katalog_temp_zadania(zadanie_id):
    katalog_t = os.path.join(pobierz_bazowy_katalog_temp(), str(zadanie_id))
    os.makedirs(katalog_t, exist_ok=True)
    return katalog_t

def wyczysc_katalog_temp_zadania(zadanie_id):
    try:
        katalog_t = os.path.join(pobierz_bazowy_katalog_temp(), str(zadanie_id))
        if os.path.exists(katalog_t):
            shutil.rmtree(katalog_t, ignore_errors=True)
    except Exception:
        pass

def wyczysc_stare_katalogi_temp():
    try:
        baza = os.path.join(tempfile.gettempdir(), "CdaUniversalDownloader_temp")
        if os.path.exists(baza):
            shutil.rmtree(baza, ignore_errors=True)
        os.makedirs(baza, exist_ok=True)
    except Exception:
        pass

def pobierz_katalog_konfiguracji():
    appdata = os.environ.get('APPDATA', str(Path.home()))
    katalog_cfg = os.path.join(appdata, "CdaUniversalDownloader")
    os.makedirs(katalog_cfg, exist_ok=True)
    return katalog_cfg

def pobierz_sciezke_ustawien():
    return os.path.join(pobierz_katalog_konfiguracji(), "ustawienia.json")

def pobierz_stara_sciezke_licznika():
    return os.path.join(pobierz_katalog_konfiguracji(), "licznik.txt")

def domyslne_ustawienia():
    return {
        "licznik": 1,
        "licznik_szerokosc": 2,
        "ciemny": True,
        "wierzch": False,
        "retro": False,
        "burn_subs": False,
        "ogladajanime": False,
        "zachowaj_oryginal": False,
        "alt_klik": False,
        "przechwytywanie_modyfikatory": ["Alt"],
        "przechwytywanie_przycisk": "left",
        "przechwytywanie_blokuj_klik": True,
        "napisy_tryb": "Brak",
        "wlasna_nazwa": False,
        "szablon_nazwy": "film nr %N%",
        "format": "Wideo + Audio (MP4)",
        "jakosc": "Najlepsza dostępna",
        "limit": "3",
        "opoznienie_aktywne": False,
        "opoznienie_sekundy": "1.0",
        "katalog": str(Path.home() / "Downloads"),
        "katalogi_zapisu": [str(Path.home() / "Downloads")],
        "aktywny_katalog_idx": 0,
        "downloads_aktywny": True
    }

MAKS_FOLDEROW_ZAPISU = 10

def pobierz_folder_downloads():
    return str(Path.home() / "Downloads")

def _klucz_porownania_folderu(sciezka):
    tekst = str(sciezka or "").strip()
    if not tekst:
        return ""
    try:
        return os.path.normcase(os.path.abspath(tekst))
    except Exception:
        return os.path.normcase(tekst.rstrip("\\/"))

def normalizuj_liste_folderow(katalogi, domyslny_katalog=None, maks=MAKS_FOLDEROW_ZAPISU):
    downloads_kat = str(domyslny_katalog or pobierz_folder_downloads()).strip()
    if not downloads_kat:
        downloads_kat = pobierz_folder_downloads()
    klucz_dl = _klucz_porownania_folderu(downloads_kat)
    wynik = [downloads_kat]
    zrodlo = katalogi if isinstance(katalogi, (list, tuple)) else []
    pozostale = zrodlo
    if zrodlo and isinstance(zrodlo[0], str) and _klucz_porownania_folderu(zrodlo[0]) == klucz_dl:
        pozostale = zrodlo[1:]
    # Deduplikuj tylko sloty dodatkowe (nr.2..nr.10) względem siebie, aby jawnie dodany nr.2 nie znikał po restarcie.
    widziane_dodatkowe = set()
    for poz in pozostale:
        if not isinstance(poz, str):
            continue
        ocz = poz.strip()
        if not ocz:
            continue
        klucz = _klucz_porownania_folderu(ocz)
        if not klucz or klucz in widziane_dodatkowe:
            continue
        widziane_dodatkowe.add(klucz)
        wynik.append(ocz)
        if len(wynik) >= maks:
            break
    return wynik

def formatuj_etykiete_folderu_zapisu(idx, sciezka, downloads_aktywny=True):
    czysta = str(sciezka or "").strip().rstrip("\\/")
    if idx == 0:
        nazwa_dl = os.path.basename(czysta) or "Downloads"
        if len(nazwa_dl) > 12:
            nazwa_dl = nazwa_dl[:10] + "…"
        return f"1. {nazwa_dl}" if downloads_aktywny else f"1. {nazwa_dl} (wył.)"
    nazwa = os.path.basename(czysta) or czysta or "Folder"
    if len(nazwa) > 16:
        nazwa = nazwa[:14] + "…"
    return f"{idx + 1}. {nazwa}"

def parsuj_indeks_etykiety_folderu(etykieta, liczba_folderow):
    m = re.match(r'^(\d+)\.\s*', str(etykieta or "").strip())
    if m:
        idx = int(m.group(1)) - 1
        if 0 <= idx < liczba_folderow:
            return idx
    return 0

DOZWOLONE_MODYFIKATORY_PRZECHW = (
    "Ctrl",
    "Prawy Ctrl",
    "Alt",
    "Prawy Alt",
    "Shift",
    "Prawy Shift",
    "Fn",
)
DOZWOLONE_PRZYCISKI_PRZECHW = ("left", "middle", "right", "xbutton1", "xbutton2")

def normalizuj_ustawienia_przechwytywania(modyfikatory, przycisk):
    czysty_przycisk = przycisk if przycisk in DOZWOLONE_PRZYCISKI_PRZECHW else "left"
    if isinstance(modyfikatory, str):
        modyfikatory = [p.strip() for p in modyfikatory.split("+") if p.strip()]
    czyste_mod = [
        m for m in DOZWOLONE_MODYFIKATORY_PRZECHW
        if isinstance(modyfikatory, (list, tuple, set)) and m in modyfikatory
    ]
    if not czyste_mod and czysty_przycisk not in ("xbutton1", "xbutton2"):
        czyste_mod = ["Alt"]
    return czyste_mod, czysty_przycisk

def formatuj_etykiete_przechwytywania(modyfikatory, przycisk, krotka=False):
    czyste_mod, czysty_prz = normalizuj_ustawienia_przechwytywania(modyfikatory, przycisk)
    nazwy_prz = {
        "left": "Klik",
        "middle": "ŚPM",
        "right": "PPM",
        "xbutton1": "Boczny 1",
        "xbutton2": "Boczny 2",
    }
    if czyste_mod:
        baza = "+".join([*czyste_mod, nazwy_prz[czysty_prz]])
    else:
        baza = nazwy_prz[czysty_prz]
    return baza if krotka else f"{baza} wideo"

def _dopasuj_modyfikatory_win(mods_cfg, key_down_fn, fn_down=False):
    lctrl = bool(key_down_fn(0xA2))
    rctrl = bool(key_down_fn(0xA3))
    lalt = bool(key_down_fn(0xA4))
    ralt = bool(key_down_fn(0xA5))
    lshift = bool(key_down_fn(0xA0))
    rshift = bool(key_down_fn(0xA1))
    fn_akt = bool(fn_down or key_down_fn(0xFF))

    # W układach klawiatury typu Polski (programisty) Prawy Alt (AltGr) generuje także syntetyczny Lewy Ctrl (0xA2).
    eff_lctrl = False if (ralt and "Ctrl" not in mods_cfg) else lctrl

    if "Prawy Ctrl" in mods_cfg and "Ctrl" in mods_cfg:
        ok_ctrl = rctrl
    elif "Prawy Ctrl" in mods_cfg:
        ok_ctrl = rctrl and not eff_lctrl
    elif "Ctrl" in mods_cfg:
        ok_ctrl = eff_lctrl or rctrl
    else:
        ok_ctrl = not (eff_lctrl or rctrl)

    if "Prawy Alt" in mods_cfg and "Alt" in mods_cfg:
        ok_alt = ralt
    elif "Prawy Alt" in mods_cfg:
        ok_alt = ralt and not lalt
    elif "Alt" in mods_cfg:
        ok_alt = lalt or ralt
    else:
        ok_alt = not (lalt or ralt)

    if "Prawy Shift" in mods_cfg and "Shift" in mods_cfg:
        ok_shift = rshift
    elif "Prawy Shift" in mods_cfg:
        ok_shift = rshift and not lshift
    elif "Shift" in mods_cfg:
        ok_shift = lshift or rshift
    else:
        ok_shift = not (lshift or rshift)

    ok_fn = fn_akt if ("Fn" in mods_cfg) else True
    return bool(ok_ctrl and ok_alt and ok_shift and ok_fn)

def parsuj_opoznienie_sekundy(tekst):
    if tekst is None:
        return 0.0
    try:
        czyste = str(tekst).strip().replace(",", ".")
        if not czyste or czyste == ".":
            return 0.0
        val = float(czyste)
        if val != val or val <= 0:
            return 0.0
        return min(3600.0, val)
    except Exception:
        return 0.0

def wczytaj_ustawienia():
    dane = domyslne_ustawienia()
    sciezka_json = pobierz_sciezke_ustawien()
    stary_licznik = pobierz_stara_sciezke_licznika()

    if os.path.exists(sciezka_json):
        try:
            with open(sciezka_json, "r", encoding="utf-8") as f:
                wczytane = json.load(f)
                if isinstance(wczytane, dict):
                    dane.update(wczytane)
        except Exception:
            pass
    elif os.path.exists(stary_licznik):
        try:
            with open(stary_licznik, "r", encoding="utf-8") as f:
                dane["licznik"] = max(1, int(f.read().strip()))
        except Exception:
            pass

    try:
        dane["licznik"] = max(1, int(dane.get("licznik", 1)))
    except Exception:
        dane["licznik"] = 1

    try:
        dane["licznik_szerokosc"] = max(2, int(dane.get("licznik_szerokosc", 2)))
    except Exception:
        dane["licznik_szerokosc"] = 2

    dane["ogladajanime"] = bool(dane.get("ogladajanime", False))
    dane["zachowaj_oryginal"] = bool(dane["ogladajanime"] and dane.get("zachowaj_oryginal", False))
    dane["opoznienie_aktywne"] = bool(dane.get("opoznienie_aktywne", False))
    opoz_raw = str(dane.get("opoznienie_sekundy", "1.0")).strip().replace(",", ".")
    if not opoz_raw or parsuj_opoznienie_sekundy(opoz_raw) < 0:
        opoz_raw = "1.0"
    dane["opoznienie_sekundy"] = opoz_raw

    mods, btn = normalizuj_ustawienia_przechwytywania(
        dane.get("przechwytywanie_modyfikatory"),
        dane.get("przechwytywanie_przycisk", "left")
    )
    dane["przechwytywanie_modyfikatory"] = mods
    dane["przechwytywanie_przycisk"] = btn
    dane["przechwytywanie_blokuj_klik"] = bool(dane.get("przechwytywanie_blokuj_klik", True))

    downloads_kat = pobierz_folder_downloads()
    wczytane_kat = dane.get("katalogi_zapisu") if isinstance(dane.get("katalogi_zapisu"), (list, tuple)) else []
    katalog_raw = dane.get("katalog")
    katalog_raw = katalog_raw.strip() if isinstance(katalog_raw, str) else ""

    kandydaci_kat = list(wczytane_kat)
    if katalog_raw and os.path.exists(katalog_raw):
        klucz_raw = _klucz_porownania_folderu(katalog_raw)
        if not kandydaci_kat:
            if klucz_raw != _klucz_porownania_folderu(downloads_kat):
                kandydaci_kat.append(katalog_raw)
        elif all(_klucz_porownania_folderu(p) != klucz_raw for p in kandydaci_kat if isinstance(p, str)):
            kandydaci_kat.append(katalog_raw)

    # Slot nr.1 (index 0) jest zawsze folderem Downloads i nie można go usunąć.
    lista_kat = normalizuj_liste_folderow(kandydaci_kat, domyslny_katalog=downloads_kat)

    dl_aktywny = bool(dane.get("downloads_aktywny", True))
    if len(lista_kat) <= 1:
        dl_aktywny = True

    try:
        znaleziony_idx = int(dane.get("aktywny_katalog_idx", 0))
    except Exception:
        znaleziony_idx = 0

    if katalog_raw and os.path.exists(katalog_raw) and "aktywny_katalog_idx" not in dane:
        klucz_akt = _klucz_porownania_folderu(katalog_raw)
        for i, sc in enumerate(lista_kat):
            if _klucz_porownania_folderu(sc) == klucz_akt:
                znaleziony_idx = i
                break

    znaleziony_idx = max(0, min(len(lista_kat) - 1, znaleziony_idx))
    if znaleziony_idx == 0 and not dl_aktywny:
        znaleziony_idx = 1 if len(lista_kat) > 1 else 0
        if znaleziony_idx == 0:
            dl_aktywny = True

    if not os.path.exists(lista_kat[znaleziony_idx]):
        istniejacy_idx = next(
            (i for i, p in enumerate(lista_kat) if os.path.exists(p) and (i > 0 or dl_aktywny)),
            None
        )
        if istniejacy_idx is not None:
            znaleziony_idx = istniejacy_idx
        else:
            dl_aktywny = True
            znaleziony_idx = 0

    dane["katalogi_zapisu"] = lista_kat
    dane["downloads_aktywny"] = dl_aktywny
    dane["aktywny_katalog_idx"] = znaleziony_idx
    dane["katalog"] = lista_kat[znaleziony_idx]

    return dane

inicjalizacja_zakonczona = False
lock = threading.RLock()
dialog_lock = threading.Lock()
_konflikt_dialog_lock = threading.Lock()
_zapis_io_lock = threading.Lock()
_zapis_timer = None
_selenium_semaphore = threading.Semaphore(1)
ui_state = domyslne_ustawienia()

def _zapisz_dane_na_dysk(dane):
    with _zapis_io_lock:
        try:
            sciezka_doc = pobierz_sciezke_ustawien()
            sciezka_tmp = sciezka_doc + ".tmp"
            with open(sciezka_tmp, "w", encoding="utf-8") as f:
                json.dump(dane, f, ensure_ascii=False, indent=2)
                f.flush()
            os.replace(sciezka_tmp, sciezka_doc)
        except Exception:
            pass

def _odczytaj_ui_do_state():
    nowy = {
        "ciemny": bool(var_ciemny.get()),
        "wierzch": bool(var_wierzch.get()),
        "retro": bool(var_retro.get()),
        "burn_subs": bool(var_burn_subs.get()),
        "ogladajanime": bool(var_ogladajanime.get()),
        "zachowaj_oryginal": bool(var_ogladajanime.get() and var_zachowaj_oryginal.get()),
        "alt_klik": bool(var_alt_klik.get()),
        "przechwytywanie_modyfikatory": list(_przechwytywanie_cfg["modyfikatory"]),
        "przechwytywanie_przycisk": _przechwytywanie_cfg["przycisk"],
        "przechwytywanie_blokuj_klik": bool(_przechwytywanie_cfg["blokuj_klik"]),
        "napisy_tryb": combo_napisy.get(),
        "wlasna_nazwa": bool(var_wlasna_nazwa.get()),
        "szablon_nazwy": var_szablon_nazwy.get(),
        "format": combo_format.get(),
        "jakosc": combo_jakosc.get(),
        "limit": combo_limit.get(),
        "opoznienie_aktywne": bool(var_opoznienie_aktywne.get()),
        "opoznienie_sekundy": var_opoznienie_sekundy.get().strip(),
        "katalog": sciezka_zapisu.get(),
        "katalogi_zapisu": list(foldery_zapisu),
        "aktywny_katalog_idx": int(aktywny_folder_idx),
        "downloads_aktywny": bool(downloads_aktywny),
    }
    with lock:
        ui_state.update(nowy)

def zapisz_ustawienia(*args, natychmiast=False):
    global _zapis_timer
    if not inicjalizacja_zakonczona:
        return
    try:
        if threading.current_thread() is threading.main_thread():
            _odczytaj_ui_do_state()

        with lock:
            dane = {
                "licznik": licznik_filmow,
                "licznik_szerokosc": licznik_szerokosc,
                "ciemny": bool(ui_state.get("ciemny", True)),
                "wierzch": bool(ui_state.get("wierzch", False)),
                "retro": bool(ui_state.get("retro", False)),
                "burn_subs": bool(ui_state.get("burn_subs", False)),
                "ogladajanime": bool(ui_state.get("ogladajanime", False)),
                "zachowaj_oryginal": bool(ui_state.get("zachowaj_oryginal", False)),
                "alt_klik": bool(ui_state.get("alt_klik", False)),
                "przechwytywanie_modyfikatory": list(ui_state.get("przechwytywanie_modyfikatory", ["Alt"])),
                "przechwytywanie_przycisk": ui_state.get("przechwytywanie_przycisk", "left"),
                "przechwytywanie_blokuj_klik": bool(ui_state.get("przechwytywanie_blokuj_klik", True)),
                "napisy_tryb": ui_state.get("napisy_tryb", "Brak"),
                "wlasna_nazwa": bool(ui_state.get("wlasna_nazwa", False)),
                "szablon_nazwy": ui_state.get("szablon_nazwy", "film nr %N%"),
                "format": ui_state.get("format", "Wideo + Audio (MP4)"),
                "jakosc": ui_state.get("jakosc", "Najlepsza dostępna"),
                "limit": str(ui_state.get("limit", "3")),
                "opoznienie_aktywne": bool(ui_state.get("opoznienie_aktywne", False)),
                "opoznienie_sekundy": str(ui_state.get("opoznienie_sekundy", "1.0")),
                "katalog": ui_state.get("katalog", str(Path.home() / "Downloads")),
                "katalogi_zapisu": list(ui_state.get("katalogi_zapisu", [ui_state.get("katalog", str(Path.home() / "Downloads"))])),
                "aktywny_katalog_idx": int(ui_state.get("aktywny_katalog_idx", 0)),
                "downloads_aktywny": bool(ui_state.get("downloads_aktywny", True)),
            }
        if natychmiast:
            _zapisz_dane_na_dysk(dane)
            return
        if _zapis_timer is not None:
            try:
                _zapis_timer.cancel()
            except Exception:
                pass
        _zapis_timer = threading.Timer(0.25, _zapisz_dane_na_dysk, args=(dane,))
        _zapis_timer.daemon = True
        _zapis_timer.start()
    except Exception:
        pass

def sprawdz_i_utworz_skrot_start_menu():
    if os.name != 'nt':
        return
    try:
        appdata = os.environ.get('APPDATA', '')
        if not appdata:
            return
        folder_start = os.path.join(appdata, 'Microsoft', 'Windows', 'Start Menu', 'Programs')
        os.makedirs(folder_start, exist_ok=True)
        sciezka_skrotu = os.path.join(folder_start, 'Cda Universal Advanced Downloader.lnk')

        sciezka_png = resource_path("ikona.png")
        wygenerowane_ico = os.path.join(pobierz_katalog_konfiguracji(), "ikona.ico")
        if HAS_PIL and os.path.exists(sciezka_png):
            try:
                img = Image.open(sciezka_png).convert("RGBA")
                img.save(wygenerowane_ico, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
            except Exception:
                pass

        if getattr(sys, 'frozen', False):
            cel = sys.executable
            katalog_roboczy = os.path.dirname(cel)
            ikona = f"{cel},0"
            argumenty = ""
        else:
            cel = sys.executable
            skrypt = os.path.abspath(__file__)
            katalog_roboczy = os.path.dirname(skrypt)
            ikona = wygenerowane_ico if os.path.exists(wygenerowane_ico) else f"{cel},0"
            argumenty = f'"{skrypt}"'

        ps_cmd = (
            f"$ws = New-Object -ComObject WScript.Shell; "
            f"$s = $ws.CreateShortcut('{sciezka_skrotu}'); "
            f"$s.TargetPath = '{cel}'; "
            f"$s.WorkingDirectory = '{katalog_roboczy}'; "
            f"$s.IconLocation = '{ikona}'; "
        )
        if argumenty:
            ps_cmd += f"$s.Arguments = '{argumenty}'; "
        ps_cmd += "$s.Save()"

        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_cmd],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=0x08000000
        )
    except Exception:
        pass

zapisane_ustawienia = wczytaj_ustawienia()
ui_state.update(zapisane_ustawienia)

kolejka_zadan = queue.Queue()
wszystkie_zadania = {}
kolejnosc_zadan = []
karty_zadan_ui = {}

aktywne_pobierania = 0
w_kolejce = 0
aktywne_wypalania = 0
_ostatni_start_zadania_mono = 0.0
_ostatni_koniec_zadania_mono = 0.0
_aktywne_docelowe_sciezki = set()
licznik_filmow = zapisane_ustawienia["licznik"]
licznik_szerokosc = max(2, int(zapisane_ustawienia.get("licznik_szerokosc", 2) or 2))
bazowy_licznik = zapisane_ustawienia["licznik"]
zarezerwowane_numery = set()
zatwierdzone_numery = set()

ostatni_podglad_url = ""
podglad_timer_id = None
_podglad_gen = 0
_status_tymczasowy_tekst = ""
_status_tymczasowy_do = 0.0
cache_info_ytdlp = {}
cache_meta_specjalne = {}
cache_inflight_events = {}
cache_meta_inflight = {}

class ZadaniePobierania:
    def __init__(self, zadanie_id, url, format_wideo, target_height, selected_quality,
                 katalog, typ, retro_mode, burn_subs, ogladajanime, sub_mode, sub_langs,
                 custom_name_enabled, assigned_number, assigned_filename,
                 initial_title=None, playlist_url=None, from_iframe=False,
                 local_convert_path=None, keep_original=False, szablon_nazwy="film nr %N%"):
        self.id = zadanie_id
        self.url = url
        self.format = format_wideo
        self.target_height = target_height
        self.selected_quality = selected_quality
        self.katalog = katalog
        self.typ = typ
        self.retro_mode = retro_mode
        self.burn_subs = bool(retro_mode and burn_subs)
        self.ogladajanime = bool(ogladajanime)
        self.keep_original = bool(self.ogladajanime and keep_original)
        self.sub_mode = sub_mode
        self.sub_langs = list(sub_langs) if sub_langs else []
        self.custom_name_enabled = custom_name_enabled
        self.szablon_nazwy = szablon_nazwy
        self.assigned_number = assigned_number
        self.assigned_filename = assigned_filename
        self.playlist_url = playlist_url
        self.from_iframe = bool(from_iframe)
        self.local_convert_path = local_convert_path

        self.title = assigned_filename or initial_title or url
        self.status = "queued"
        self.status_text = "Oczekuje w kolejce..."
        self.progress = 0.0
        self.output_path = None
        self.version = 1

        self.pause_requested = threading.Event()
        self.cancel_requested = threading.Event()

    def touch(self):
        self.version += 1

def zamknij_okno_modalne(dlg):
    try:
        dlg.grab_release()
    except Exception:
        pass
    try:
        dlg.withdraw()
    except Exception:
        pass
    try:
        dlg.after(15, dlg.destroy)
    except Exception:
        try:
            dlg.destroy()
        except Exception:
            pass
    try:
        okno.after(30, okno.focus_force)
    except Exception:
        pass

def _podnies_okno_modalne(win, grab=True):
    try:
        if not win or not win.winfo_exists():
            return
        try:
            win.lift()
        except Exception:
            pass
        if grab:
            try:
                win.grab_set()
            except Exception:
                pass
    except Exception:
        pass

def _zaznacz_tekst_entry(entry):
    try:
        entry.focus_set()
    except Exception:
        pass
    try:
        wew = getattr(entry, "_entry", None)
        if wew is not None and hasattr(wew, "select_range"):
            wew.select_range(0, "end")
            return
    except Exception:
        pass
    try:
        if hasattr(entry, "select_from") and hasattr(entry, "select_to"):
            entry.select_from(0)
            entry.select_to("end")
            return
    except Exception:
        pass
    try:
        if hasattr(entry, "select_range"):
            entry.select_range(0, "end")
    except Exception:
        pass

def _konfiguruj_okno_modalne(dlg, tytul, dlg_w, dlg_h, grab=True):
    try:
        dlg.title(tytul)
    except Exception:
        pass
    try:
        ustaw_ikone_okna(dlg)
    except Exception:
        pass
    try:
        pozycjonuj_okno_obok(dlg, dlg_w, dlg_h)
    except Exception:
        pass
    try:
        dlg.resizable(False, False)
    except Exception:
        pass
    try:
        dlg.transient(okno)
    except Exception:
        pass
    try:
        dlg.attributes('-topmost', True)
    except Exception:
        pass
    try:
        dlg.after(15, lambda w=dlg, g=grab: _podnies_okno_modalne(w, grab=g))
    except Exception:
        pass

def pozycjonuj_okno_obok(dlg, dlg_w, dlg_h):
    okno.update_idletasks()
    main_x = okno.winfo_x()
    main_y = okno.winfo_y()
    main_w = okno.winfo_width()
    screen_w = okno.winfo_screenwidth()
    screen_h = okno.winfo_screenheight()
    odstep = 12

    pos_x_prawa = main_x + main_w + odstep
    if pos_x_prawa + dlg_w <= screen_w:
        pos_x = pos_x_prawa
    else:
        pos_x = max(0, main_x - dlg_w - odstep)

    pos_y = max(0, min(main_y, screen_h - dlg_h - 40))
    dlg.geometry(f"{dlg_w}x{dlg_h}+{pos_x}+{pos_y}")

def wyciagnij_src_z_tagu_iframe(tag_html):
    for attr_name in ("src", "data-src", "data-lazy-src"):
        m_quoted = re.search(
            rf'\b{attr_name}\s*=\s*(["\'])(.*?)\1',
            tag_html,
            re.IGNORECASE | re.DOTALL
        )
        if m_quoted:
            kandydat = html.unescape(m_quoted.group(2)).strip()
            if kandydat and not kandydat.lower().startswith(("about:", "javascript:", "data:")):
                if kandydat.startswith("//"):
                    kandydat = "https:" + kandydat
                return kandydat

        m_unquoted = re.search(
            rf'\b{attr_name}\s*=\s*([^\s"\'>]+)',
            tag_html,
            re.IGNORECASE
        )
        if m_unquoted:
            kandydat = html.unescape(m_unquoted.group(1)).strip()
            if kandydat and not kandydat.lower().startswith(("about:", "javascript:", "data:")):
                if kandydat.startswith("//"):
                    kandydat = "https:" + kandydat
                return kandydat
    return None

def wyodrebnij_linki_z_tekstu(tekst):
    if not tekst:
        return ""
    odkodowany = html.unescape(tekst)

    def _zastap_iframe(match):
        tag = match.group(0)
        src_url = wyciagnij_src_z_tagu_iframe(tag)
        if src_url:
            return f" {src_url} "
        return " "

    return re.sub(
        r'<iframe\b[^>]*>(?:.*?</iframe>)?',
        _zastap_iframe,
        odkodowany,
        flags=re.IGNORECASE | re.DOTALL
    )

def parsuj_liste_linkow(tekst):
    oczyszczony = wyodrebnij_linki_z_tekstu(tekst)
    wynik = []
    for czesc in re.split(r'[\n,]+', oczyszczony):
        czesc = czesc.strip()
        if not czesc:
            continue
        for u in re.split(r'\s+(?=https?://)', czesc, flags=re.IGNORECASE):
            u = u.strip()
            if u.startswith("//"):
                u = "https:" + u
            if u:
                wynik.append(u)
    return wynik

def normalizuj_pole_linkow_jesli_iframe():
    try:
        obecny = pole_linkow.get("1.0", "end")
        if "<iframe" in obecny.lower() and ">" in obecny:
            linki = parsuj_liste_linkow(obecny)
            if linki:
                pole_linkow.delete("1.0", "end")
                pole_linkow.insert("1.0", ", ".join(linki))
    except Exception:
        pass

def jest_vk_url(url):
    return bool(re.search(r'(?:vkvideo\.ru|vk\.com|vk\.ru)/', url.strip(), re.IGNORECASE))

def normalizuj_url_vk(url):
    u = html.unescape(url.strip())
    if u.startswith("//"):
        u = "https:" + u
    if 'video_ext.php' in u.lower():
        return u
    parsed = urlparse(u)
    qs = parse_qs(parsed.query)
    list_param = qs.get('list', [None])[0]
    m = re.search(r'(?:vkvideo\.ru|vk\.com|vk\.ru)/(?:video|clip)(-?\d+_\d+)', u, re.IGNORECASE)
    if not m:
        m = re.search(r'[?&]z=(?:video|clip)(-?\d+_\d+)', u, re.IGNORECASE)
    if m:
        baza = f"https://vkvideo.ru/video{m.group(1)}"
        if list_param:
            return f"{baza}?list={list_param}"
        return baza
    return re.sub(r'https?://(?:m\.)?vk\.com/', 'https://vkvideo.ru/', u, flags=re.IGNORECASE)

def jest_youtube_url(url):
    return bool(url and re.search(r'(?:youtube\.com|youtu\.be|youtube-nocookie\.com)/', url.strip(), re.IGNORECASE))

def znajdz_ffmpeg():
    exe_name = 'ffmpeg.exe' if os.name == 'nt' else 'ffmpeg'
    kandydaci_katalogow = [
        resource_path("."),
        os.path.dirname(os.path.abspath(__file__)),
        os.getcwd(),
    ]
    for kat in kandydaci_katalogow:
        if not kat:
            continue
        pelna = os.path.join(kat, exe_name)
        if os.path.isfile(pelna):
            return pelna, os.path.abspath(kat)
    znaleziony = shutil.which('ffmpeg')
    if znaleziony and os.path.isfile(znaleziony):
        return znaleziony, os.path.dirname(os.path.abspath(znaleziony))
    return 'ffmpeg', None

def bazowe_opcje_ytdlp(url=None, allow_vk=False):
    opts = {
        'quiet': True,
        'no_warnings': True,
        'nocolor': True,
        'socket_timeout': 15,
        'source_address': '0.0.0.0',
        'retries': 5,
        'fragment_retries': 5,
        'concurrent_fragment_downloads': 16,
        'buffersize': 1024 * 1024,
        'http_chunk_size': 10 * 1024 * 1024,
    }
    if not jest_youtube_url(url):
        opts['http_headers'] = {
            'User-Agent': DEFAULT_USER_AGENT,
            'Accept-Language': 'pl-PL,pl;q=0.9,en-US;q=0.8,en;q=0.7',
        }
    if url and jest_vk_url(url) and not allow_vk:
        opts['allowed_extractors'] = ['default', '-VK', '-Generic']
        opts.setdefault('http_headers', {})['Referer'] = 'https://vkvideo.ru/'
    return opts

def pobierz_z_cache_lub_ytdlp(url, opts_extra=None, allow_vk=False):
    zapytanie_url = normalizuj_url_vk(url) if jest_vk_url(url) else url
    cache_key = f"{int(allow_vk)}::{zapytanie_url}"
    teraz = time.time()
    czeka_na_inny_watek = False
    ev = None

    with lock:
        wpis = cache_info_ytdlp.get(cache_key)
        if wpis and (teraz - wpis["ts"] < 120):
            return wpis["info"]

        if cache_key in cache_inflight_events:
            ev = cache_inflight_events[cache_key]
            czeka_na_inny_watek = True
        else:
            ev = threading.Event()
            cache_inflight_events[cache_key] = ev

    if czeka_na_inny_watek:
        ev.wait(timeout=20)
        with lock:
            wpis = cache_info_ytdlp.get(cache_key)
            if wpis and (time.time() - wpis["ts"] < 120):
                return wpis["info"]

    try:
        logger = YtdlpLogger()
        opts = bazowe_opcje_ytdlp(zapytanie_url, allow_vk=allow_vk)
        opts['noplaylist'] = True
        opts['logger'] = logger
        if opts_extra:
            opts.update(opts_extra)

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(zapytanie_url, download=False)
        except Exception as e:
            szczegol = logger.last_error() or str(e)
            raise Exception(szczegol)

        if info and '_type' in info and info['_type'] == 'playlist' and info.get('entries'):
            info = info['entries'][0]

        if info:
            ts_now = time.time()
            with lock:
                cache_info_ytdlp[cache_key] = {"ts": ts_now, "info": info}
                cache_info_ytdlp[url] = {"ts": ts_now, "info": info}
        return info
    finally:
        with lock:
            popped = cache_inflight_events.pop(cache_key, None)
            if popped:
                popped.set()

def wyciagnij_url_playlisty(url):
    try:
        parsed = urlparse(url.strip())
        host = parsed.netloc.lower()
        path = parsed.path.lower()
        qs = parse_qs(parsed.query)
        if 'youtube.com' in host or 'youtu.be' in host:
            if 'list' in qs and qs['list']:
                list_id = qs['list'][0].strip()
                if '/playlist' in path:
                    return f"https://www.youtube.com/playlist?list={list_id}"
                if list_id and not list_id.startswith('RD'):
                    return f"https://www.youtube.com/playlist?list={list_id}"
            return None
        if '/sets/' in path or '/playlist' in path or '/album/' in path:
            return url
    except Exception:
        pass
    return None

def wklej_link():
    try:
        zawartosc = okno.clipboard_get().strip()
        if zawartosc:
            przetworzone = parsuj_liste_linkow(zawartosc)
            tekst_do_wstawienia = ", ".join(przetworzone) if przetworzone else zawartosc
            obecny = pole_linkow.get("1.0", "end").strip()
            if obecny and not obecny.endswith(","):
                pole_linkow.insert("end", ", " + tekst_do_wstawienia + ", ")
            else:
                pole_linkow.insert("end", tekst_do_wstawienia + ", ")
            zaplanuj_podglad_linku()
    except tk.TclError:
        pass

def wyczysc_linki():
    pole_linkow.delete("1.0", "end")
    wyczysc_podglad_linku()

def obsluga_drop(event):
    wrzucony_tekst = event.data
    if wrzucony_tekst:
        wrzucony_tekst = wrzucony_tekst.strip('{}').strip()
        przetworzone = parsuj_liste_linkow(wrzucony_tekst)
        tekst_do_wstawienia = ", ".join(przetworzone) if przetworzone else wrzucony_tekst
        obecny = pole_linkow.get("1.0", "end").strip()
        if obecny and not obecny.endswith(","):
            pole_linkow.insert("end", ", " + tekst_do_wstawienia + ", ")
        else:
            pole_linkow.insert("end", tekst_do_wstawienia + ", ")
        zaplanuj_podglad_linku()

def odswiez_kontrolki_folderow_zapisu():
    global aktywny_folder_idx, downloads_aktywny
    dl_kat = pobierz_folder_downloads()
    if not foldery_zapisu:
        foldery_zapisu.append(dl_kat)
    elif _klucz_porownania_folderu(foldery_zapisu[0]) != _klucz_porownania_folderu(dl_kat):
        # Slot nr.1 (index 0) zawsze pozostaje folderem Downloads.
        if _klucz_porownania_folderu(dl_kat) in {_klucz_porownania_folderu(p) for p in foldery_zapisu}:
            foldery_zapisu[:] = normalizuj_liste_folderow(foldery_zapisu, domyslny_katalog=dl_kat)
        else:
            foldery_zapisu.insert(0, dl_kat)
            if len(foldery_zapisu) > MAKS_FOLDEROW_ZAPISU:
                foldery_zapisu.pop()

    if len(foldery_zapisu) <= 1 and not downloads_aktywny:
        downloads_aktywny = True

    aktywny_folder_idx = max(0, min(len(foldery_zapisu) - 1, int(aktywny_folder_idx)))
    if aktywny_folder_idx == 0 and not downloads_aktywny:
        aktywny_folder_idx = 1 if len(foldery_zapisu) > 1 else 0
        if aktywny_folder_idx == 0:
            downloads_aktywny = True

    aktywna_sciezka = foldery_zapisu[aktywny_folder_idx]
    sciezka_zapisu.set(aktywna_sciezka)

    etykiety = [
        formatuj_etykiete_folderu_zapisu(i, p, downloads_aktywny=downloads_aktywny)
        for i, p in enumerate(foldery_zapisu)
    ]
    combo_foldery_zapisu.configure(values=etykiety)
    var_wybrany_folder_etykieta.set(etykiety[aktywny_folder_idx])
    lbl_folder_zapisu.configure(text=f"Folder zapisu ({len(foldery_zapisu)}/{MAKS_FOLDEROW_ZAPISU}):")

    btn_dodaj_folder.configure(state="normal" if len(foldery_zapisu) < MAKS_FOLDEROW_ZAPISU else "disabled")
    # Nr.1 (Downloads) nie można usunąć ani nadpisać — można go wyłącznie wyłączyć/włączyć.
    btn_usun_folder.configure(state="normal" if (aktywny_folder_idx > 0 and len(foldery_zapisu) > 1) else "disabled")
    btn_zmien_folder.configure(state="normal" if aktywny_folder_idx > 0 else "disabled")

    if downloads_aktywny:
        btn_toggle_downloads.configure(
            text="Wył. nr.1",
            fg_color=("#757575", "#424242"),
            hover_color=("#616161", "#303030")
        )
    else:
        btn_toggle_downloads.configure(
            text="Wł. nr.1",
            fg_color="#2e7d32",
            hover_color="#1b5e20"
        )

def przelacz_downloads_aktywny():
    global downloads_aktywny, aktywny_folder_idx
    if downloads_aktywny:
        if len(foldery_zapisu) <= 1:
            pokaz_komunikat(
                "Folder nr.1 (Downloads)",
                "Nie można wyłączyć Downloads",
                "Dodaj najpierw co najmniej jeden inny folder zapisu (nr.2–10), aby móc wyłączyć domyślny folder Downloads.",
                typ="ostrzezenie"
            )
            return
        downloads_aktywny = False
        if aktywny_folder_idx == 0:
            aktywny_folder_idx = 1
    else:
        downloads_aktywny = True
    odswiez_kontrolki_folderow_zapisu()
    zapisz_ustawienia()

def ustaw_folder_zapisu_w_slocie(nowy_folder, docelowy_nr=2):
    global aktywny_folder_idx, downloads_aktywny
    raw = str(nowy_folder or "").strip()
    if not raw or not os.path.isdir(raw):
        return False
    czysta = os.path.normpath(raw)

    try:
        nr = int(docelowy_nr)
    except Exception:
        nr = 2
    nr = max(2, min(MAKS_FOLDEROW_ZAPISU, nr))
    docelowy_idx = nr - 1

    dl_kat = pobierz_folder_downloads()
    if not foldery_zapisu:
        foldery_zapisu.append(dl_kat)
    klucz_nowy = _klucz_porownania_folderu(czysta)

    # Usuń duplikat tylko z późniejszych slotów (indeks > docelowy_idx), aby nie przesunąć wybranego numeru.
    for i in range(len(foldery_zapisu) - 1, docelowy_idx, -1):
        if _klucz_porownania_folderu(foldery_zapisu[i]) == klucz_nowy:
            foldery_zapisu.pop(i)

    if docelowy_idx >= len(foldery_zapisu):
        # Tworzy nowy slot (np. nr.2 gdy istnieje tylko nr.1 Downloads).
        foldery_zapisu.append(czysta)
        docelowy_idx = len(foldery_zapisu) - 1
    else:
        foldery_zapisu[docelowy_idx] = czysta

    aktywny_folder_idx = docelowy_idx
    odswiez_kontrolki_folderow_zapisu()
    zapisz_ustawienia()
    return True

def ustaw_folder_zapisu_nr2(nowy_folder):
    return ustaw_folder_zapisu_w_slocie(nowy_folder, 2)

def zmien_aktywny_folder_z_listy(wybrana_etykieta):
    global aktywny_folder_idx
    nowy_idx = parsuj_indeks_etykiety_folderu(wybrana_etykieta, len(foldery_zapisu))
    if nowy_idx == 0 and not downloads_aktywny:
        pokaz_komunikat(
            "Folder nr.1 (Downloads)",
            "Folder Downloads jest wyłączony",
            "Kliknij „Wł. nr.1”, aby ponownie włączyć domyślny folder Downloads.",
            typ="info"
        )
        odswiez_kontrolki_folderow_zapisu()
        return
    aktywny_folder_idx = nowy_idx
    odswiez_kontrolki_folderow_zapisu()
    zapisz_ustawienia()

def dodaj_folder_zapisu():
    global aktywny_folder_idx, downloads_aktywny
    if len(foldery_zapisu) >= MAKS_FOLDEROW_ZAPISU:
        pokaz_komunikat(
            "Limit folderów",
            "Osiągnięto limit miejsc zapisu",
            f"Możesz dodać maksymalnie {MAKS_FOLDEROW_ZAPISU} folderów zapisu.\nUsuń jeden z istniejących (nr.2–10), aby dodać nowy.",
            typ="ostrzezenie"
        )
        return
    folder = filedialog.askdirectory(
        initialdir=sciezka_zapisu.get(),
        title=f"Dodaj folder zapisu ({len(foldery_zapisu) + 1}/{MAKS_FOLDEROW_ZAPISU})"
    )
    if not folder:
        return
    folder = folder.strip()
    klucz = _klucz_porownania_folderu(folder)
    for i, istniejacy in enumerate(foldery_zapisu):
        if _klucz_porownania_folderu(istniejacy) == klucz:
            if i == 0:
                downloads_aktywny = True
            aktywny_folder_idx = i
            odswiez_kontrolki_folderow_zapisu()
            zapisz_ustawienia()
            return
    foldery_zapisu.append(folder)
    aktywny_folder_idx = len(foldery_zapisu) - 1
    odswiez_kontrolki_folderow_zapisu()
    zapisz_ustawienia()

def usun_folder_zapisu():
    global aktywny_folder_idx, downloads_aktywny
    # Slot nr.1 (Downloads) nie może zostać usunięty — można go tylko wyłączyć.
    if aktywny_folder_idx <= 0 or len(foldery_zapisu) <= 1:
        return
    foldery_zapisu.pop(aktywny_folder_idx)
    if aktywny_folder_idx >= len(foldery_zapisu):
        aktywny_folder_idx = len(foldery_zapisu) - 1
    if len(foldery_zapisu) <= 1:
        downloads_aktywny = True
        aktywny_folder_idx = 0
    odswiez_kontrolki_folderow_zapisu()
    zapisz_ustawienia()

def wybierz_folder():
    global aktywny_folder_idx, downloads_aktywny
    # Slot nr.1 (Downloads) jest zablokowany i nie można go nadpisać.
    if aktywny_folder_idx <= 0:
        return
    folder = filedialog.askdirectory(initialdir=sciezka_zapisu.get(), title="Wybierz folder pobierania")
    if not folder:
        return
    folder = folder.strip()
    klucz = _klucz_porownania_folderu(folder)
    for i, istniejacy in enumerate(foldery_zapisu):
        if i != aktywny_folder_idx and _klucz_porownania_folderu(istniejacy) == klucz:
            if i == 0:
                downloads_aktywny = True
            aktywny_folder_idx = i
            odswiez_kontrolki_folderow_zapisu()
            zapisz_ustawienia()
            return
    foldery_zapisu[aktywny_folder_idx] = folder
    odswiez_kontrolki_folderow_zapisu()
    zapisz_ustawienia()

def otworz_folder(sciezka=None):
    cel = sciezka if sciezka and os.path.exists(sciezka) else sciezka_zapisu.get()
    if os.path.exists(cel):
        if os.path.isfile(cel):
            subprocess.Popen(['explorer', '/select,', os.path.normpath(cel)])
        else:
            os.startfile(cel)
    else:
        pokaz_komunikat("Błąd", "Nie znaleziono folderu", "Wybrany folder nie istnieje na tym komputerze!", typ="blad")

def tylko_cyfry(nowa_wartosc):
    return nowa_wartosc == "" or nowa_wartosc.isdigit()

def tylko_liczba_dziesietna(nowa_wartosc):
    if nowa_wartosc == "":
        return True
    return bool(re.match(r'^\d{0,4}(?:[.,]\d{0,3})?$', nowa_wartosc))

def formatuj_numer_licznika(numer, szerokosc=None):
    w = licznik_szerokosc if szerokosc is None else szerokosc
    eff_w = max(2, int(w or 2))
    return str(numer).zfill(eff_w)

def odswiez_podglad_licznika():
    with lock:
        aktualny_tekst = formatuj_numer_licznika(licznik_filmow, licznik_szerokosc)
    if var_licznik_input.get() != aktualny_tekst:
        var_licznik_input.set(aktualny_tekst)

def ustaw_wartosc_licznika_z_tekstu(tekst_liczby):
    global licznik_filmow, bazowy_licznik, licznik_szerokosc
    t = tekst_liczby.strip()
    if not t.isdigit():
        return
    val = int(t)
    if val < 1:
        val = 1
    szer = len(t) if (len(t) > 2 and t.startswith("0")) else 2
    with lock:
        licznik_filmow = val
        bazowy_licznik = val
        licznik_szerokosc = szer
        zarezerwowane_numery.clear()
        zatwierdzone_numery.clear()
    odswiez_podglad_licznika()
    zapisz_ustawienia()

def on_licznik_zmiana(*args):
    global licznik_filmow, bazowy_licznik, licznik_szerokosc
    tekst = var_licznik_input.get().strip()
    if tekst.isdigit():
        val = int(tekst)
        if val >= 1:
            nowa_szer = len(tekst) if (len(tekst) > 2 and tekst.startswith("0")) else 2
            zmieniono = False
            with lock:
                if licznik_filmow != val or licznik_szerokosc != nowa_szer:
                    licznik_filmow = val
                    bazowy_licznik = val
                    licznik_szerokosc = nowa_szer
                    zarezerwowane_numery.clear()
                    zatwierdzone_numery.clear()
                    zmieniono = True
            if zmieniono:
                zapisz_ustawienia()

def on_licznik_focus_out(event=None):
    odswiez_podglad_licznika()

def zmien_licznik_o(delta):
    global licznik_filmow, bazowy_licznik
    with lock:
        nowa = max(1, int(licznik_filmow) + int(delta))
        licznik_filmow = nowa
        bazowy_licznik = nowa
        zarezerwowane_numery.clear()
        zatwierdzone_numery.clear()
    odswiez_podglad_licznika()
    zapisz_ustawienia()

def resetuj_licznik():
    global licznik_filmow, bazowy_licznik, licznik_szerokosc
    with lock:
        licznik_filmow = 1
        bazowy_licznik = 1
        licznik_szerokosc = 2
        zarezerwowane_numery.clear()
        zatwierdzone_numery.clear()
    odswiez_podglad_licznika()
    zapisz_ustawienia()

def zarezerwuj_kolejny_numer():
    global licznik_filmow
    with lock:
        nr = licznik_filmow
        zarezerwowane_numery.add(nr)
        licznik_filmow += 1
    return nr

def zwolnij_numer_licznika(numer):
    global licznik_filmow
    if numer is None:
        return False
    zmieniono = False
    with lock:
        zarezerwowane_numery.discard(numer)
        while (
            licznik_filmow > bazowy_licznik
            and (licznik_filmow - 1) not in zarezerwowane_numery
            and (licznik_filmow - 1) not in zatwierdzone_numery
        ):
            licznik_filmow -= 1
            zmieniono = True
    return zmieniono

def zatwierdz_numer_licznika(numer):
    global bazowy_licznik
    if numer is None:
        return
    with lock:
        zarezerwowane_numery.discard(numer)
        zatwierdzone_numery.add(numer)
        if numer + 1 > bazowy_licznik:
            bazowy_licznik = numer + 1

def pokaz_komunikat(tytul, naglowek, tresc, typ="info"):
    okno_komunikatu = ctk.CTkToplevel(okno)
    _konfiguruj_okno_modalne(okno_komunikatu, tytul, 440, 240, grab=True)

    kolor_naglowka = ("#1a1a1a", "#ffffff")
    if typ == "blad":
        kolor_naglowka = ("#d32f2f", "#ff5252")
    elif typ == "ostrzezenie":
        kolor_naglowka = ("#ef6c00", "#ffb74d")

    ctk.CTkLabel(
        okno_komunikatu,
        text=naglowek,
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=kolor_naglowka
    ).pack(pady=(16, 8), padx=16)

    txt_tresc = ctk.CTkTextbox(okno_komunikatu, height=105, font=ctk.CTkFont(size=12), wrap="word")
    txt_tresc.insert("1.0", tresc)
    txt_tresc.configure(state="disabled")
    txt_tresc.pack(fill="x", padx=16, pady=(0, 12))

    def zamknij():
        zamknij_okno_modalne(okno_komunikatu)

    okno_komunikatu.protocol("WM_DELETE_WINDOW", zamknij)
    ctk.CTkButton(okno_komunikatu, text="Rozumiem", width=120, command=zamknij).pack(pady=(0, 14))

def zapytaj_o_zamiane_numeru_na_n(nazwa_pliku, kandydaci, folder_pliku=None):
    ostatni = kandydaci[-1]
    wykryta_liczba_str = ostatni.group(0)
    nazwa_ostatni = nazwa_pliku[:ostatni.start()] + "%N%" + nazwa_pliku[ostatni.end():]

    czesci_wszystkie = []
    poprz = 0
    for m in kandydaci:
        czesci_wszystkie.append(nazwa_pliku[poprz:m.start()])
        czesci_wszystkie.append("%N%")
        poprz = m.end()
    czesci_wszystkie.append(nazwa_pliku[poprz:])
    nazwa_wszystkie = "".join(czesci_wszystkie)

    czysty_folder = str(folder_pliku or "").strip()
    ma_folder_do_slota = bool(czysty_folder)
    try:
        liczba_istniejacych = max(1, len(foldery_zapisu))
    except Exception:
        liczba_istniejacych = 1
    maks_slot_dialog = min(MAKS_FOLDEROW_ZAPISU, liczba_istniejacych + 1)
    dostepne_sloty = [f"nr.{n}" for n in range(2, maks_slot_dialog + 1)] or ["nr.2"]

    dlg = ctk.CTkToplevel(okno)
    dlg_h = 408 if ma_folder_do_slota else 360
    _konfiguruj_okno_modalne(dlg, "Wykryto numer odcinka", 560, dlg_h, grab=True)

    ctk.CTkLabel(
        dlg,
        text="Wykryto numer odcinka w nazwie pliku",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=("#1565c0", "#42a5f5")
    ).pack(pady=(14, 6), padx=16)

    if len(kandydaci) == 1:
        tresc = (
            f"Skopiowana nazwa: {nazwa_pliku}\n"
            f"Wykryta liczba: \"{wykryta_liczba_str}\"\n"
            f"Po zamianie: {nazwa_ostatni}\n\n"
            f"Czy zamienić wykrytą liczbę na zmienną %N%?"
        )
    else:
        lista_liczb = ", ".join(f'"{m.group(0)}"' for m in kandydaci)
        tresc = (
            f"Skopiowana nazwa: {nazwa_pliku}\n"
            f"Wykryte liczby: {lista_liczb}\n"
            f"Zamiana numeru odcinka: {nazwa_ostatni}\n"
            f"Zamiana wszystkich liczb: {nazwa_wszystkie}\n\n"
            f"Czy zamienić te liczby na zmienną %N%?"
        )

    txt = ctk.CTkTextbox(dlg, height=130, font=ctk.CTkFont(size=12), wrap="word")
    txt.insert("1.0", tresc)
    txt.configure(state="disabled")
    txt.pack(fill="x", padx=16, pady=(0, 12))

    var_wczytaj_do_n = tk.BooleanVar(value=False)
    var_ustaw_folder_nr2 = tk.BooleanVar(value=False)
    var_nr_slotu = tk.StringVar(value=dostepne_sloty[0])

    def pobierz_wybrany_slot():
        tekst_slotu = str(var_nr_slotu.get() or "nr.2").replace("nr.", "").strip()
        try:
            return max(2, min(MAKS_FOLDEROW_ZAPISU, int(tekst_slotu)))
        except Exception:
            return 2

    def wybierz(nowy_szablon, wymus_wczytaj=False, anulowano=False):
        if not anulowano:
            if wymus_wczytaj or bool(var_wczytaj_do_n.get()):
                ustaw_wartosc_licznika_z_tekstu(wykryta_liczba_str)
            if ma_folder_do_slota and bool(var_ustaw_folder_nr2.get()):
                ustaw_folder_zapisu_w_slocie(czysty_folder, pobierz_wybrany_slot())
            var_szablon_nazwy.set(nowy_szablon)
            zapisz_ustawienia()
        zamknij_okno_modalne(dlg)

    dlg.protocol("WM_DELETE_WINDOW", lambda: wybierz(nazwa_pliku, anulowano=True))

    ramka_btn = ctk.CTkFrame(dlg, fg_color="transparent")
    ramka_btn.pack(pady=(0, 8))

    if len(kandydaci) == 1:
        ctk.CTkButton(
            ramka_btn,
            text="Tak, zamień na %N%",
            fg_color="#2e7d32",
            hover_color="#1b5e20",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=175,
            command=lambda: wybierz(nazwa_ostatni)
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            ramka_btn,
            text="Nie, zostaw oryginał",
            fg_color=("#757575", "#424242"),
            hover_color=("#616161", "#303030"),
            font=ctk.CTkFont(size=12, weight="bold"),
            width=165,
            command=lambda: wybierz(nazwa_pliku)
        ).pack(side="left", padx=6)
    else:
        ctk.CTkButton(
            ramka_btn,
            text=f'Zamień "{wykryta_liczba_str}" na %N%',
            fg_color="#2e7d32",
            hover_color="#1b5e20",
            font=ctk.CTkFont(size=11, weight="bold"),
            width=165,
            command=lambda: wybierz(nazwa_ostatni)
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            ramka_btn,
            text="Zamień wszystkie",
            fg_color=("#1565c0", "#1976d2"),
            font=ctk.CTkFont(size=11, weight="bold"),
            width=145,
            command=lambda: wybierz(nazwa_wszystkie)
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            ramka_btn,
            text="Zostaw oryginał",
            fg_color=("#757575", "#424242"),
            font=ctk.CTkFont(size=11, weight="bold"),
            width=135,
            command=lambda: wybierz(nazwa_pliku)
        ).pack(side="left", padx=4)

    ramka_btn_combo = ctk.CTkFrame(dlg, fg_color="transparent")
    ramka_btn_combo.pack(pady=(0, 10))

    tekst_combo = (
        f"Zamień na %N% i wczytaj liczbę ({wykryta_liczba_str})"
        if len(kandydaci) == 1
        else f'Zamień "{wykryta_liczba_str}" na %N% i wczytaj liczbę'
    )
    ctk.CTkButton(
        ramka_btn_combo,
        text=tekst_combo,
        fg_color=("#1565c0", "#1976d2"),
        hover_color=("#0d47a1", "#1565c0"),
        font=ctk.CTkFont(size=12, weight="bold"),
        height=32,
        width=360,
        command=lambda: wybierz(nazwa_ostatni, wymus_wczytaj=True)
    ).pack()

    ctk.CTkCheckBox(
        dlg,
        text=f"Wczytaj liczbę ({wykryta_liczba_str}) do zmiennej %N%",
        variable=var_wczytaj_do_n,
        font=ctk.CTkFont(size=12, weight="bold")
    ).pack(pady=(0, 8 if ma_folder_do_slota else 14))

    if ma_folder_do_slota:
        ramka_folder_slot = ctk.CTkFrame(dlg, fg_color="transparent")
        ramka_folder_slot.pack(pady=(0, 14))

        chk_folder_slot = ctk.CTkCheckBox(
            ramka_folder_slot,
            text="",
            variable=var_ustaw_folder_nr2,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        chk_folder_slot.pack(side="left", padx=(0, 8))

        def aktualizuj_tekst_folder_slot(_val=None):
            nr = pobierz_wybrany_slot()
            if nr <= liczba_istniejacych:
                chk_folder_slot.configure(text="Zamień folder zapisu:")
            else:
                chk_folder_slot.configure(text="Dodaj folder pliku jako:")

        combo_slot_folderu = ctk.CTkOptionMenu(
            ramka_folder_slot,
            variable=var_nr_slotu,
            values=dostepne_sloty,
            width=82,
            height=26,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=aktualizuj_tekst_folder_slot
        )
        combo_slot_folderu.pack(side="left")
        aktualizuj_tekst_folder_slot()

def wybierz_plik_do_nazwy():
    wybrany = filedialog.askopenfilename(
        initialdir=sciezka_zapisu.get(),
        title="Wybierz plik, aby skopiować jego nazwę",
        filetypes=[("Wszystkie pliki", "*.*")]
    )
    if not wybrany:
        return

    folder_pliku = os.path.dirname(wybrany)
    nazwa_pliku = os.path.splitext(os.path.basename(wybrany))[0].strip()
    if not nazwa_pliku:
        nazwa_pliku = os.path.basename(wybrany).strip()
    if not nazwa_pliku:
        return

    if not var_wlasna_nazwa.get():
        var_wlasna_nazwa.set(True)
        aktualizuj_wyglad_sekcji_nazwy()

    dopasowania = list(re.finditer(r'\d+', nazwa_pliku))
    kandydaci = [
        m for m in dopasowania
        if not (
            m.group(0) in {"2160", "1440", "1080", "720", "480", "360", "240", "144"}
            and m.end() < len(nazwa_pliku)
            and nazwa_pliku[m.end()].lower() == "p"
        )
    ]
    if not kandydaci:
        kandydaci = dopasowania

    if not kandydaci:
        var_szablon_nazwy.set(nazwa_pliku)
        zapisz_ustawienia()
        return

    zapytaj_o_zamiane_numeru_na_n(nazwa_pliku, kandydaci, folder_pliku=folder_pliku)

def formatuj_czas_trwania(sekundy):
    if not sekundy:
        return ""
    try:
        s = int(sekundy)
        h, rem = divmod(s, 3600)
        m, sec = divmod(rem, 60)
        if h > 0:
            return f"{h}:{m:02d}:{sec:02d}"
        return f"{m:02d}:{sec:02d}"
    except Exception:
        return ""

def wyciagnij_dostepne_wysokosci(info):
    dostepne = set()
    if not info:
        return dostepne
    for f in info.get('formats') or []:
        if not isinstance(f, dict):
            continue
        vcodec = f.get('vcodec')
        if vcodec == 'none':
            continue
        w = f.get('width')
        h = f.get('height')
        if w and h:
            dostepne.add(int(min(w, h)))
        elif h:
            dostepne.add(int(h))
        else:
            note = str(f.get('format_note') or f.get('format') or '')
            m_res = re.search(r'\b(2160|1440|1080|720|480|360|240|144)p?\b', note)
            if m_res and (vcodec not in (None, 'none') or f.get('acodec') in (None, 'none') or 'p' in m_res.group(0)):
                dostepne.add(int(m_res.group(1)))
    return dostepne

def wyciagnij_dostepne_napisy(info):
    napisy = {}
    if not info:
        return napisy
    for src_key, is_auto in [('subtitles', False), ('automatic_captions', True)]:
        sub_dict = info.get(src_key) or {}
        if not isinstance(sub_dict, dict):
            continue
        for lang_code, tracks in sub_dict.items():
            if not tracks or lang_code == 'live_chat':
                continue
            nazwa = lang_code
            if isinstance(tracks, list) and tracks and isinstance(tracks[0], dict):
                nazwa = tracks[0].get('name') or lang_code
            etykieta = f"{nazwa} ({lang_code})" + (" [auto]" if is_auto else "")
            if lang_code not in napisy:
                napisy[lang_code] = etykieta
    return napisy

def wybierz_alternatywna_wysokosc(dostepne_wysokosci, docelowa_wysokosc):
    posortowane = sorted(dostepne_wysokosci, reverse=True)
    nizsze = [h for h in posortowane if h < docelowa_wysokosc]
    if nizsze:
        return max(nizsze)
    wyzsze = [h for h in posortowane if h > docelowa_wysokosc]
    if wyzsze:
        return min(wyzsze)
    return posortowane[0]

def _czekaj_na_okno_modalne(zdarzenie, dlg_ref, dialog_err, zadanie=None):
    while not zdarzenie.wait(timeout=0.2):
        if zadanie is not None and (zadanie.cancel_requested.is_set() or zadanie.pause_requested.is_set()):
            def _zamknij_zdalnie():
                w = dlg_ref.get("win")
                if w is not None:
                    try:
                        if w.winfo_exists():
                            zamknij_okno_modalne(w)
                    except Exception:
                        pass
                zdarzenie.set()
            try:
                okno.after(0, _zamknij_zdalnie)
            except Exception:
                pass
            if zadanie.cancel_requested.is_set():
                raise AnulowanoPrzezUzytkownika()
            raise WstrzymanoPrzezUzytkownika()
    if dialog_err[0] is not None:
        raise Exception(f"Błąd okna dialogowego: {dialog_err[0]}")

def zapytaj_o_rozdzielczosc_i_nazwe(org_url, tytul_filmu, wybrana_res_str, dostepne_wysokosci,
                                   alternatywna_wysokosc, custom_name_enabled,
                                   domyslnie_licz_do_licznika, aktualna_nazwa, zadanie=None):
    while not dialog_lock.acquire(timeout=0.1):
        if zadanie is not None:
            if zadanie.cancel_requested.is_set():
                raise AnulowanoPrzezUzytkownika()
            if zadanie.pause_requested.is_set():
                raise WstrzymanoPrzezUzytkownika()
    try:
        zdarzenie = threading.Event()
        dlg_ref = {"win": None}
        dialog_err = [None]
        wynik = {
            "kontynuowac": False,
            "wlasna_nazwa_wlaczona": bool(custom_name_enabled),
            "nowa_nazwa": aktualna_nazwa or "",
            "licz_do_licznika": bool(domyslnie_licz_do_licznika)
        }

        def otworz_okno_decyzji():
            okno_dec = None
            try:
                dlg_w = 480
                dlg_h = 385

                okno_dec = ctk.CTkToplevel(okno)
                dlg_ref["win"] = okno_dec
                _konfiguruj_okno_modalne(okno_dec, "Niedostępna jakość wideo", dlg_w, dlg_h, grab=True)

                ctk.CTkLabel(
                    okno_dec,
                    text=f"Wybrana jakość ({wybrana_res_str}) nie jest dostępna",
                    font=ctk.CTkFont(size=14, weight="bold"),
                    text_color=("#ef6c00", "#ffb74d")
                ).pack(pady=(14, 6), padx=15)

                lista_dostepnych = ", ".join(f"{h}p" for h in sorted(dostepne_wysokosci, reverse=True))
                opis_filmu = tytul_filmu if tytul_filmu else org_url
                if len(opis_filmu) > 58:
                    opis_filmu = opis_filmu[:55] + "..."

                tresc = (
                    f"Film: {opis_filmu}\n"
                    f"Dostępne rozdzielczości: {lista_dostepnych}\n\n"
                    f"Czy pobierać dalej w dostępnej rozdzielczości {alternatywna_wysokosc}p?"
                )

                txt_info = ctk.CTkTextbox(okno_dec, height=86, font=ctk.CTkFont(size=12), wrap="word")
                txt_info.insert("1.0", tresc)
                txt_info.configure(state="disabled")
                txt_info.pack(fill="x", padx=16, pady=(2, 10))

                wstepna_nazwa = aktualna_nazwa if aktualna_nazwa else var_szablon_nazwy.get()
                var_lokalne_wlasna_nazwa = tk.BooleanVar(value=bool(custom_name_enabled))
                var_lokalna_nazwa = tk.StringVar(value=wstepna_nazwa or "")
                var_lokalny_licznik = tk.BooleanVar(value=bool(domyslnie_licz_do_licznika))

                ramka_lokalna = ctk.CTkFrame(okno_dec, fg_color="transparent")
                ramka_lokalna.pack(fill="x", padx=16, pady=(0, 8))

                entry_lokalna = ctk.CTkEntry(ramka_lokalna, textvariable=var_lokalna_nazwa, height=30)
                chk_lokalny_licznik = ctk.CTkCheckBox(
                    ramka_lokalna,
                    text="Licz do licznika (%N%)",
                    variable=var_lokalny_licznik,
                    font=ctk.CTkFont(size=12, weight="bold")
                )

                def odswiez_stan_pol_dialogu():
                    aktywne = bool(var_lokalne_wlasna_nazwa.get())
                    if aktywne:
                        entry_lokalna.configure(
                            state="normal",
                            fg_color=("#F9F9FA", "#343638"),
                            text_color=("#1a1a1a", "#DCE4EE"),
                            border_color=("#979DA2", "#565B5E")
                        )
                        chk_lokalny_licznik.configure(
                            state="normal",
                            text_color=("#1a1a1a", "#DCE4EE")
                        )
                    else:
                        entry_lokalna.configure(
                            state="disabled",
                            fg_color=("#E0E0E0", "#232323"),
                            text_color=("gray55", "gray45"),
                            border_color=("#CCCCCC", "#383838")
                        )
                        chk_lokalny_licznik.configure(
                            state="disabled",
                            text_color=("gray55", "gray45")
                        )

                ctk.CTkCheckBox(
                    ramka_lokalna,
                    text="Zapisz jako (tylko dla tego pliku):",
                    variable=var_lokalne_wlasna_nazwa,
                    font=ctk.CTkFont(size=12, weight="bold"),
                    command=odswiez_stan_pol_dialogu
                ).pack(anchor="w", pady=(0, 5))

                entry_lokalna.pack(fill="x")
                chk_lokalny_licznik.pack(anchor="w", pady=(8, 0))
                odswiez_stan_pol_dialogu()

                if bool(var_lokalne_wlasna_nazwa.get()):
                    _zaznacz_tekst_entry(entry_lokalna)

                def zakoncz_dialog(kontynuowac):
                    if zdarzenie.is_set():
                        return
                    wynik["kontynuowac"] = kontynuowac
                    wynik["wlasna_nazwa_wlaczona"] = bool(var_lokalne_wlasna_nazwa.get())
                    wynik["nowa_nazwa"] = var_lokalna_nazwa.get().strip()
                    wynik["licz_do_licznika"] = bool(var_lokalne_wlasna_nazwa.get()) and bool(var_lokalny_licznik.get())
                    zamknij_okno_modalne(okno_dec)
                    zdarzenie.set()

                okno_dec.protocol("WM_DELETE_WINDOW", lambda: zakoncz_dialog(False))

                ramka_btn = ctk.CTkFrame(okno_dec, fg_color="transparent")
                ramka_btn.pack(pady=(6, 14))

                ctk.CTkButton(
                    ramka_btn,
                    text=f"Pobierz ({alternatywna_wysokosc}p)",
                    fg_color="#2e7d32",
                    hover_color="#1b5e20",
                    font=ctk.CTkFont(size=13, weight="bold"),
                    width=155,
                    command=lambda: zakoncz_dialog(True)
                ).pack(side="left", padx=8)

                ctk.CTkButton(
                    ramka_btn,
                    text="Anuluj",
                    fg_color=("#757575", "#424242"),
                    hover_color=("#616161", "#303030"),
                    font=ctk.CTkFont(size=13, weight="bold"),
                    width=120,
                    command=lambda: zakoncz_dialog(False)
                ).pack(side="left", padx=8)
            except Exception as exc:
                dialog_err[0] = str(exc) or type(exc).__name__
                if okno_dec is not None:
                    zamknij_okno_modalne(okno_dec)
                zdarzenie.set()

        okno.after(0, otworz_okno_decyzji)
        _czekaj_na_okno_modalne(zdarzenie, dlg_ref, dialog_err, zadanie=zadanie)
        return (
            wynik["kontynuowac"],
            wynik["wlasna_nazwa_wlaczona"],
            wynik["nowa_nazwa"],
            wynik["licz_do_licznika"]
        )
    finally:
        try:
            dialog_lock.release()
        except Exception:
            pass

def zapytaj_o_odcinki_playlisty(tytul_playlisty, wpisy, zadanie=None):
    while not dialog_lock.acquire(timeout=0.1):
        if zadanie is not None:
            if zadanie.cancel_requested.is_set():
                raise AnulowanoPrzezUzytkownika()
            if zadanie.pause_requested.is_set():
                raise WstrzymanoPrzezUzytkownika()
    try:
        zdarzenie = threading.Event()
        dlg_ref = {"win": None}
        dialog_err = [None]
        wynik = {
            "wybrane_wpisy": [],
            "podfolder": True
        }

        def otworz_okno_playlisty():
            dlg = None
            try:
                dlg_w = 560
                dlg_h = 520

                dlg = ctk.CTkToplevel(okno)
                dlg_ref["win"] = dlg
                _konfiguruj_okno_modalne(dlg, "Wybór odcinków z playlisty", dlg_w, dlg_h, grab=True)

                ctk.CTkLabel(
                    dlg,
                    text=f"Playlista: {(tytul_playlisty or 'Playlista')[:55]}",
                    font=ctk.CTkFont(size=14, weight="bold")
                ).pack(anchor="w", padx=16, pady=(14, 2))

                ctk.CTkLabel(
                    dlg,
                    text=f"Znaleziono {len(wpisy)} pozycji. Zaznacz odcinki do pobrania:",
                    font=ctk.CTkFont(size=12),
                    text_color=("gray30", "gray75")
                ).pack(anchor="w", padx=16, pady=(0, 8))

                ramka_narzedzi = ctk.CTkFrame(dlg, fg_color="transparent")
                ramka_narzedzi.pack(fill="x", padx=16, pady=(0, 8))

                zmienne_odcinkow = []

                def ustaw_wszystkie(stan):
                    for v in zmienne_odcinkow:
                        v.set(stan)

                ctk.CTkButton(ramka_narzedzi, text="Zaznacz wszystkie", width=125, height=28, command=lambda: ustaw_wszystkie(True)).pack(side="left", padx=(0, 6))
                ctk.CTkButton(ramka_narzedzi, text="Odznacz wszystkie", width=125, height=28, fg_color=("#757575", "#424242"), command=lambda: ustaw_wszystkie(False)).pack(side="left", padx=(0, 12))

                ctk.CTkLabel(ramka_narzedzi, text="Zakres:", font=ctk.CTkFont(size=12)).pack(side="left", padx=(4, 4))
                ent_od = ctk.CTkEntry(ramka_narzedzi, width=45, height=28, justify="center")
                ent_od.insert(0, "1")
                ent_od.pack(side="left")
                ctk.CTkLabel(ramka_narzedzi, text="-", font=ctk.CTkFont(size=12)).pack(side="left", padx=3)
                ent_do = ctk.CTkEntry(ramka_narzedzi, width=45, height=28, justify="center")
                ent_do.insert(0, str(len(wpisy)))
                ent_do.pack(side="left", padx=(0, 6))

                def zaznacz_zakres():
                    try:
                        a = max(1, int(ent_od.get().strip()))
                        b = min(len(wpisy), int(ent_do.get().strip()))
                        for idx_z, v in enumerate(zmienne_odcinkow, 1):
                            v.set(a <= idx_z <= b)
                    except ValueError:
                        pass

                ctk.CTkButton(ramka_narzedzi, text="Zastosuj", width=70, height=28, command=zaznacz_zakres).pack(side="left")

                lista_scroll = ctk.CTkScrollableFrame(dlg, height=275)
                lista_scroll.pack(fill="both", expand=True, padx=16, pady=(0, 8))

                for idx_ep, ep in enumerate(wpisy, 1):
                    var_ep = tk.BooleanVar(value=True)
                    zmienne_odcinkow.append(var_ep)
                    tyt = ep.get('title') or f"Odcinek {idx_ep}"
                    czas = formatuj_czas_trwania(ep.get('duration'))
                    etykieta = f"{idx_ep}. {tyt}" + (f" [{czas}]" if czas else "")
                    if len(etykieta) > 68:
                        etykieta = etykieta[:65] + "..."
                    ctk.CTkCheckBox(lista_scroll, text=etykieta, variable=var_ep, font=ctk.CTkFont(size=12)).pack(anchor="w", pady=3, padx=4)

                var_podfolder = tk.BooleanVar(value=True)
                ctk.CTkCheckBox(
                    dlg,
                    text="Zapisz w podfolderze o nazwie playlisty",
                    variable=var_podfolder,
                    font=ctk.CTkFont(size=12, weight="bold")
                ).pack(anchor="w", padx=16, pady=(0, 10))

                def zakoncz(potwierdz):
                    if zdarzenie.is_set():
                        return
                    if potwierdz:
                        wynik["wybrane_wpisy"] = [ep for ep, v in zip(wpisy, zmienne_odcinkow) if v.get()]
                        wynik["podfolder"] = bool(var_podfolder.get())
                    zamknij_okno_modalne(dlg)
                    zdarzenie.set()

                dlg.protocol("WM_DELETE_WINDOW", lambda: zakoncz(False))

                ramka_dol = ctk.CTkFrame(dlg, fg_color="transparent")
                ramka_dol.pack(pady=(0, 14))

                ctk.CTkButton(
                    ramka_dol,
                    text="Dodaj zaznaczone",
                    fg_color="#2e7d32",
                    hover_color="#1b5e20",
                    font=ctk.CTkFont(size=13, weight="bold"),
                    width=165,
                    command=lambda: zakoncz(True)
                ).pack(side="left", padx=8)

                ctk.CTkButton(
                    ramka_dol,
                    text="Anuluj",
                    fg_color=("#757575", "#424242"),
                    hover_color=("#616161", "#303030"),
                    font=ctk.CTkFont(size=13, weight="bold"),
                    width=120,
                    command=lambda: zakoncz(False)
                ).pack(side="left", padx=8)
            except Exception as exc:
                dialog_err[0] = str(exc) or type(exc).__name__
                if dlg is not None:
                    zamknij_okno_modalne(dlg)
                zdarzenie.set()

        okno.after(0, otworz_okno_playlisty)
        _czekaj_na_okno_modalne(zdarzenie, dlg_ref, dialog_err, zadanie=zadanie)
        return wynik["wybrane_wpisy"], wynik["podfolder"]
    finally:
        try:
            dialog_lock.release()
        except Exception:
            pass

def zapytaj_o_jezyki_napisow(tytul_filmu, dostepne_napisy, zadanie=None):
    while not dialog_lock.acquire(timeout=0.1):
        if zadanie is not None:
            if zadanie.cancel_requested.is_set():
                raise AnulowanoPrzezUzytkownika()
            if zadanie.pause_requested.is_set():
                raise WstrzymanoPrzezUzytkownika()
    try:
        zdarzenie = threading.Event()
        dlg_ref = {"win": None}
        dialog_err = [None]
        wynik = {"wybrane": []}

        def otworz_okno_napisow():
            dlg = None
            try:
                dlg = ctk.CTkToplevel(okno)
                dlg_ref["win"] = dlg
                _konfiguruj_okno_modalne(dlg, "Wybór napisów", 440, 410, grab=True)

                ctk.CTkLabel(
                    dlg,
                    text="Wybierz języki napisów do pobrania",
                    font=ctk.CTkFont(size=14, weight="bold")
                ).pack(anchor="w", padx=16, pady=(14, 2))

                ctk.CTkLabel(
                    dlg,
                    text=(tytul_filmu or "")[:55],
                    font=ctk.CTkFont(size=12),
                    text_color=("gray30", "gray75")
                ).pack(anchor="w", padx=16, pady=(0, 8))

                scroll = ctk.CTkScrollableFrame(dlg, height=245)
                scroll.pack(fill="both", expand=True, padx=16, pady=(0, 10))

                zmienne_lang = {}
                for code, label in dostepne_napisy.items():
                    domyslnie = code.startswith('pl') or code.startswith('en')
                    v = tk.BooleanVar(value=domyslnie)
                    zmienne_lang[code] = v
                    ctk.CTkCheckBox(scroll, text=label, variable=v, font=ctk.CTkFont(size=12)).pack(anchor="w", pady=3, padx=4)

                def zakoncz(potwierdz):
                    if zdarzenie.is_set():
                        return
                    if potwierdz:
                        wynik["wybrane"] = [c for c, v in zmienne_lang.items() if v.get()]
                    zamknij_okno_modalne(dlg)
                    zdarzenie.set()

                dlg.protocol("WM_DELETE_WINDOW", lambda: zakoncz(False))

                ramka_btn = ctk.CTkFrame(dlg, fg_color="transparent")
                ramka_btn.pack(pady=(0, 14))

                ctk.CTkButton(ramka_btn, text="Zatwierdź", fg_color="#2e7d32", hover_color="#1b5e20", width=130, command=lambda: zakoncz(True)).pack(side="left", padx=8)
                ctk.CTkButton(ramka_btn, text="Pomiń napisy", fg_color=("#757575", "#424242"), width=130, command=lambda: zakoncz(False)).pack(side="left", padx=8)
            except Exception as exc:
                dialog_err[0] = str(exc) or type(exc).__name__
                if dlg is not None:
                    zamknij_okno_modalne(dlg)
                zdarzenie.set()

        okno.after(0, otworz_okno_napisow)
        _czekaj_na_okno_modalne(zdarzenie, dlg_ref, dialog_err, zadanie=zadanie)
        return wynik["wybrane"]
    finally:
        try:
            dialog_lock.release()
        except Exception:
            pass

def zbuduj_bezpieczna_nazwe_pliku(szablon, numer=None, sufiks_duplikatu=0, szerokosc=None):
    tekst_szablonu = szablon.strip() if szablon and szablon.strip() else "film nr %N%"
    if numer is not None and "%N%" in tekst_szablonu:
        sformatowany_nr = formatuj_numer_licznika(numer, szerokosc)
        nazwa = tekst_szablonu.replace("%N%", sformatowany_nr)
    else:
        nazwa = tekst_szablonu.replace("%N%", "").strip()
    nazwa = re.sub(r'[\\/*?:"<>|]', "", nazwa).strip()
    if not nazwa:
        nazwa = f"film_{formatuj_numer_licznika(numer, szerokosc)}" if numer is not None else "film"
    if sufiks_duplikatu > 0:
        nazwa = f"{nazwa} ({sufiks_duplikatu + 1})"
    return nazwa

def buduj_format_ytdlp(typ_pobierania, docelowa_wysokosc, is_portrait=False, prefer_progressive=False):
    if "Tylko Audio" in typ_pobierania:
        return "bestaudio/best"

    dim = "width" if is_portrait else "height"
    if docelowa_wysokosc:
        if "Tylko Wideo" in typ_pobierania:
            return (
                f"bv*[{dim}<={docelowa_wysokosc}]/"
                f"bestvideo[{dim}<={docelowa_wysokosc}]/"
                f"b[{dim}<={docelowa_wysokosc}]/bv*/best"
            )
        if prefer_progressive:
            return (
                f"best[{dim}<={docelowa_wysokosc}]/"
                f"b[{dim}<={docelowa_wysokosc}]/"
                f"bv*[{dim}<={docelowa_wysokosc}]+ba/"
                f"bestvideo[{dim}<={docelowa_wysokosc}]+bestaudio/"
                f"best/bv*+ba"
            )
        return (
            f"bv*[{dim}<={docelowa_wysokosc}]+ba/"
            f"best[{dim}<={docelowa_wysokosc}]/"
            f"b[{dim}<={docelowa_wysokosc}]/"
            f"bestvideo[{dim}<={docelowa_wysokosc}]+bestaudio/"
            f"bv*+ba/best"
        )
    else:
        if "Tylko Wideo" in typ_pobierania:
            return "bv*/bestvideo/best"
        return "bv*+ba/bestvideo+bestaudio/best"

def wybierz_optymalny_format_dla_info(info, typ_pobierania, docelowa_wysokosc):
    if "Tylko Audio" in typ_pobierania:
        return "bestaudio/best"

    formats = (info or {}).get('formats') or []
    if not docelowa_wysokosc:
        return buduj_format_ytdlp(typ_pobierania, None)

    ma_numeryczne = False
    dopasowane_landscape = []
    dopasowane_portrait = []
    dopasowane_note_ids = []

    for f in formats:
        if not isinstance(f, dict) or f.get('vcodec') == 'none':
            continue
        w = f.get('width')
        h = f.get('height')
        fid = f.get('format_id')
        has_audio = f.get('acodec') not in (None, 'none')

        if w and h:
            ma_numeryczne = True
            min_dim = int(min(w, h))
            if min_dim <= docelowa_wysokosc:
                if h > w:
                    dopasowane_portrait.append((min_dim, has_audio, fid))
                else:
                    dopasowane_landscape.append((min_dim, has_audio, fid))
        elif h:
            ma_numeryczne = True
            if int(h) <= docelowa_wysokosc:
                dopasowane_landscape.append((int(h), has_audio, fid))
        else:
            note = str(f.get('format_note') or f.get('format') or '')
            m_res = re.search(r'\b(2160|1440|1080|720|480|360|240|144)p?\b', note)
            if m_res and fid:
                res_val = int(m_res.group(1))
                if res_val <= docelowa_wysokosc:
                    dopasowane_note_ids.append((res_val, has_audio, str(fid)))

    max_land = max((x[0] for x in dopasowane_landscape), default=0)
    max_port = max((x[0] for x in dopasowane_portrait), default=0)
    max_note = max((x[0] for x in dopasowane_note_ids), default=0)

    if max_note > max(max_land, max_port):
        najlepsze_note = [x for x in dopasowane_note_ids if x[0] == max_note]
        z_audio = [x[2] for x in najlepsze_note if x[1]]
        bez_audio = [x[2] for x in najlepsze_note if not x[1]]
        if "Tylko Wideo" in typ_pobierania:
            wyb_id = (bez_audio or z_audio)[0]
            return f"{wyb_id}/bv*/best"
        if bez_audio:
            return f"{bez_audio[0]}+bestaudio/{bez_audio[0]}/bv*+ba/best"
        if z_audio:
            return f"{z_audio[0]}/bv*+ba/best"

    is_portrait = bool(ma_numeryczne and max_port > max_land)
    aktywne_dop = dopasowane_portrait if is_portrait else dopasowane_landscape
    max_dash = max((x[0] for x in aktywne_dop if not x[1]), default=0)
    max_prog = max((x[0] for x in aktywne_dop if x[1]), default=0)
    prefer_progressive = bool(max_prog > max_dash)

    return buduj_format_ytdlp(
        typ_pobierania,
        docelowa_wysokosc,
        is_portrait=is_portrait,
        prefer_progressive=prefer_progressive
    )

def zbuduj_docelowe_sciezki_pobierania(katalog_doc, baza_nazwy, rozszerzenie, is_keep_original=False):
    ext_norm = rozszerzenie if str(rozszerzenie).startswith(".") else f".{rozszerzenie}"
    sciezki = [os.path.join(katalog_doc, f"{baza_nazwy}{ext_norm}")]
    if is_keep_original and ext_norm.lower() != ".mp3":
        sciezki.append(os.path.join(katalog_doc, f"{baza_nazwy}_Konwert.mp4"))
    return sciezki

def znajdz_istniejace_pliki_docelowe(sciezki, aktywne_sciezki=None):
    akt_set = aktywne_sciezki or set()
    znalezione = []
    for p in sciezki:
        norm_p = os.path.normcase(os.path.abspath(p))
        if os.path.exists(p) or norm_p in akt_set:
            znalezione.append(p)
    return znalezione

def zaproponuj_wolna_nazwe_pliku(katalog_doc, baza_nazwy, rozszerzenie, is_keep_original=False, aktywne_sciezki=None):
    baza_czysta = re.sub(r'[\\/*?:"<>|]', "", str(baza_nazwy or "film")).strip() or "film"
    nr = 2
    while nr < 10000:
        kandydat = f"{baza_czysta} ({nr})"
        sc = zbuduj_docelowe_sciezki_pobierania(katalog_doc, kandydat, rozszerzenie, is_keep_original)
        if not znajdz_istniejace_pliki_docelowe(sc, aktywne_sciezki):
            return kandydat
        nr += 1
    return f"{baza_czysta}_{int(time.time())}"

def wylicz_baze_nazwy_ytdlp(info, fallback_title="Video"):
    if info and isinstance(info, dict):
        try:
            with yt_dlp.YoutubeDL({'quiet': True, 'no_warnings': True, 'outtmpl': '%(title)s.%(ext)s'}) as y_tmp:
                prep = y_tmp.prepare_filename(info)
                baza = os.path.splitext(os.path.basename(prep))[0]
                if baza:
                    return baza
        except Exception:
            pass
        tyt = info.get('title')
        if tyt:
            return re.sub(r'[\\/*?:"<>|]', "", str(tyt)).strip() or fallback_title
    return re.sub(r'[\\/*?:"<>|]', "", str(fallback_title or "Video")).strip() or "Video"

def zbuduj_sciezke_konwert(katalog_doc, baza_nazwy, zastap=False):
    wyjscie = os.path.join(katalog_doc, f"{baza_nazwy}_Konwert.mp4")
    if zastap:
        return wyjscie
    licznik_dup = 2
    while os.path.exists(wyjscie):
        wyjscie = os.path.join(katalog_doc, f"{baza_nazwy}_Konwert ({licznik_dup}).mp4")
        licznik_dup += 1
    return wyjscie

def zapytaj_o_konflikt_pliku(zadanie, katalog_doc, baza_nazwy, rozszerzenie, is_keep_original, slot_ctx):
    sciezki_start = zbuduj_docelowe_sciezki_pobierania(katalog_doc, baza_nazwy, rozszerzenie, is_keep_original)
    with lock:
        konflikty = znajdz_istniejace_pliki_docelowe(sciezki_start, _aktywne_docelowe_sciezki)
        if not konflikty:
            for p in sciezki_start:
                _aktywne_docelowe_sciezki.add(os.path.normcase(os.path.abspath(p)))
                if slot_ctx is not None:
                    slot_ctx["zarejestrowane"].append(os.path.normcase(os.path.abspath(p)))
            return "proceed", baza_nazwy, sciezki_start

    # Zwolnij slot na czas oczekiwania na decyzję użytkownika, aby pozostałe filmy pobierały się normalnie
    if slot_ctx is not None:
        slot_ctx["release"]()

    with lock:
        zadanie.status = "waiting"
        zadanie.status_text = "Plik już istnieje — oczekiwanie na decyzję..."
        zadanie.touch()

    while not _konflikt_dialog_lock.acquire(timeout=0.1):
        if zadanie.cancel_requested.is_set():
            raise AnulowanoPrzezUzytkownika()
        if zadanie.pause_requested.is_set():
            raise WstrzymanoPrzezUzytkownika()

    try:
        with lock:
            konflikty_akt = znajdz_istniejace_pliki_docelowe(sciezki_start, _aktywne_docelowe_sciezki)
            if not konflikty_akt:
                reacq_ok = True
            else:
                reacq_ok = False
                sugerowana = zaproponuj_wolna_nazwe_pliku(
                    katalog_doc, baza_nazwy, rozszerzenie, is_keep_original, _aktywne_docelowe_sciezki
                )

        if reacq_ok:
            if slot_ctx is not None:
                slot_ctx["reacquire"]()
            with lock:
                for p in sciezki_start:
                    np = os.path.normcase(os.path.abspath(p))
                    _aktywne_docelowe_sciezki.add(np)
                    if slot_ctx is not None:
                        slot_ctx["zarejestrowane"].append(np)
            return "proceed", baza_nazwy, sciezki_start

        zdarzenie = threading.Event()
        wynik = {"akcja": "skip", "nowa_nazwa": sugerowana}
        dlg_ref = {"win": None}
        dialog_err = [None]

        def otworz_okno_konfliktu():
            dlg = None
            try:
                dlg = ctk.CTkToplevel(okno)
                dlg_ref["win"] = dlg
                _konfiguruj_okno_modalne(dlg, "Plik już istnieje", 515, 360, grab=False)

                ctk.CTkLabel(
                    dlg,
                    text="Plik o tej nazwie już istnieje w folderze zapisu",
                    font=ctk.CTkFont(size=14, weight="bold"),
                    text_color=("#ef6c00", "#ffb74d")
                ).pack(anchor="w", padx=16, pady=(14, 4))

                lista_konf = "\n".join(f"• {os.path.basename(k)}" for k in konflikty_akt)
                tresc = (
                    f"Folder: {katalog_doc}\n"
                    f"Istniejące pliki:\n{lista_konf}\n\n"
                    f"Wybierz, czy chcesz zastąpić plik, podać inną nazwę dla tego filmu, czy pominąć pobieranie "
                    f"(pozostałe filmy z kolejki pobierają się w tym czasie bez przerwy)."
                )
                txt_info = ctk.CTkTextbox(dlg, height=112, font=ctk.CTkFont(size=12), wrap="word")
                txt_info.insert("1.0", tresc)
                txt_info.configure(state="disabled")
                txt_info.pack(fill="x", padx=16, pady=(0, 10))

                ctk.CTkLabel(
                    dlg,
                    text="Nowa nazwa pliku (bez rozszerzenia):",
                    font=ctk.CTkFont(size=12, weight="bold")
                ).pack(anchor="w", padx=16, pady=(0, 4))

                var_nowa_nazwa = tk.StringVar(value=sugerowana)
                entry_nowa = ctk.CTkEntry(dlg, textvariable=var_nowa_nazwa, height=30)
                entry_nowa.pack(fill="x", padx=16, pady=(0, 4))

                lbl_walidacja = ctk.CTkLabel(
                    dlg,
                    text="",
                    font=ctk.CTkFont(size=11, weight="bold"),
                    text_color=("#c62828", "#ef5350")
                )
                lbl_walidacja.pack(anchor="w", padx=16, pady=(0, 8))

                def zakoncz(akcja, nowa_baza=None):
                    if zdarzenie.is_set():
                        return
                    wynik["akcja"] = akcja
                    if nowa_baza is not None:
                        wynik["nowa_nazwa"] = nowa_baza
                    zamknij_okno_modalne(dlg)
                    zdarzenie.set()

                def wybierz_nowa_nazwe():
                    surowa = var_nowa_nazwa.get().strip()
                    oczyszczona = re.sub(r'[\\/*?:"<>|]', "", surowa).strip()
                    if not oczyszczona:
                        lbl_walidacja.configure(text="Wpisz poprawną nazwę pliku!")
                        return
                    sprawdz_sc = zbuduj_docelowe_sciezki_pobierania(katalog_doc, oczyszczona, rozszerzenie, is_keep_original)
                    with lock:
                        istn = znajdz_istniejace_pliki_docelowe(sprawdz_sc, _aktywne_docelowe_sciezki)
                    if istn:
                        lbl_walidacja.configure(text=f"Plik „{os.path.basename(istn[0])}” też już istnieje — wybierz inną nazwę!")
                        return
                    zakoncz("rename", oczyszczona)

                dlg.protocol("WM_DELETE_WINDOW", lambda: zakoncz("skip"))

                ramka_btn = ctk.CTkFrame(dlg, fg_color="transparent")
                ramka_btn.pack(fill="x", padx=16, pady=(2, 14))

                ctk.CTkButton(
                    ramka_btn,
                    text="Pobierz i zastąp",
                    fg_color=("#ef6c00", "#e65100"),
                    hover_color=("#e65100", "#bf360c"),
                    font=ctk.CTkFont(size=12, weight="bold"),
                    width=135,
                    height=32,
                    command=lambda: zakoncz("overwrite", baza_nazwy)
                ).pack(side="left", padx=(0, 6))

                ctk.CTkButton(
                    ramka_btn,
                    text="Pobierz z nową nazwą",
                    fg_color="#2e7d32",
                    hover_color="#1b5e20",
                    font=ctk.CTkFont(size=12, weight="bold"),
                    width=165,
                    height=32,
                    command=wybierz_nowa_nazwe
                ).pack(side="left", padx=6)

                ctk.CTkButton(
                    ramka_btn,
                    text="Nie pobieraj",
                    fg_color=("#757575", "#424242"),
                    hover_color=("#616161", "#303030"),
                    font=ctk.CTkFont(size=12, weight="bold"),
                    width=115,
                    height=32,
                    command=lambda: zakoncz("skip")
                ).pack(side="right")

                _zaznacz_tekst_entry(entry_nowa)
            except Exception as exc:
                dialog_err[0] = str(exc) or type(exc).__name__
                if dlg is not None:
                    zamknij_okno_modalne(dlg)
                zdarzenie.set()

        okno.after(0, otworz_okno_konfliktu)
        _czekaj_na_okno_modalne(zdarzenie, dlg_ref, dialog_err, zadanie=zadanie)
    finally:
        try:
            _konflikt_dialog_lock.release()
        except Exception:
            pass

    akcja = wynik["akcja"]
    if akcja == "skip":
        raise PominietoPrzezUzytkownika()

    wybrana_baza = baza_nazwy if akcja == "overwrite" else (wynik["nowa_nazwa"] or baza_nazwy)
    nowe_sciezki = zbuduj_docelowe_sciezki_pobierania(katalog_doc, wybrana_baza, rozszerzenie, is_keep_original)

    if slot_ctx is not None:
        slot_ctx["reacquire"]()

    with lock:
        for p in nowe_sciezki:
            np = os.path.normcase(os.path.abspath(p))
            _aktywne_docelowe_sciezki.add(np)
            if slot_ctx is not None:
                slot_ctx["zarejestrowane"].append(np)

    return akcja, wybrana_baza, nowe_sciezki

def pobierz_jezyki_z_ustawienia(tryb_napisow):
    if tryb_napisow == "Polski (pl)":
        return ["pl"]
    if tryb_napisow == "Angielski (en)":
        return ["en"]
    if tryb_napisow == "Polski + Angielski (pl, en)":
        return ["pl", "en"]
    return []

def zarejestruj_i_kolejkuj_zadanie(zadanie_obj):
    global w_kolejce
    with lock:
        wszystkie_zadania[zadanie_obj.id] = zadanie_obj
        if zadanie_obj.id not in kolejnosc_zadan:
            kolejnosc_zadan.append(zadanie_obj.id)
        w_kolejce += 1
        kolejka_zadan.put(zadanie_obj)

def konwertuj_lokalny_film():
    wybrane_pliki = filedialog.askopenfilenames(
        initialdir=sciezka_zapisu.get(),
        title="Wybierz film(y) do zmiany kolorów (ogladajanime mode)",
        filetypes=[
            ("Pliki wideo", "*.mp4 *.mkv *.avi *.webm *.mov *.flv *.ts *.m4v"),
            ("Wszystkie pliki", "*.*")
        ]
    )
    if not wybrane_pliki:
        return

    baza_czasu = time.time_ns()
    for idx, sciezka_pliku in enumerate(wybrane_pliki):
        if not sciezka_pliku or not os.path.exists(sciezka_pliku):
            continue
        katalog_pliku = os.path.dirname(sciezka_pliku)
        nazwa_bazowa = os.path.splitext(os.path.basename(sciezka_pliku))[0]
        zad = ZadaniePobierania(
            zadanie_id=f"{baza_czasu}_conv_{idx}",
            url=sciezka_pliku,
            format_wideo="best",
            target_height=None,
            selected_quality="Oryginał",
            katalog=katalog_pliku,
            typ="Wideo + Audio (MP4)",
            retro_mode=False,
            burn_subs=False,
            ogladajanime=True,
            sub_mode="Brak",
            sub_langs=[],
            custom_name_enabled=False,
            assigned_number=None,
            assigned_filename=None,
            initial_title=f"[Konwersja] {nazwa_bazowa}",
            playlist_url=None,
            from_iframe=False,
            local_convert_path=sciezka_pliku,
            keep_original=False
        )
        zarejestruj_i_kolejkuj_zadanie(zad)

def dodaj_do_kolejki():
    surowy_przed_norm = pole_linkow.get("1.0", "end").strip()
    byl_iframe = "<iframe" in surowy_przed_norm.lower()
    normalizuj_pole_linkow_jesli_iframe()
    tekst = pole_linkow.get("1.0", "end").strip()
    urls = parsuj_liste_linkow(tekst)

    if not urls:
        pokaz_komunikat("Brak linku", "Uwaga!", "Pole z linkami jest puste.\nWklej co najmniej jeden link do filmu lub kod <iframe>.", typ="ostrzezenie")
        return

    typ_pobierania = combo_format.get()
    wybrana_jakosc = combo_jakosc.get()
    tryb_retro = bool(var_retro.get())
    tryb_burn = bool(var_retro.get() and var_burn_subs.get())
    tryb_ogladajanime = bool(var_ogladajanime.get())
    tryb_zachowaj_oryginal = bool(tryb_ogladajanime and var_zachowaj_oryginal.get())
    tryb_napisow = combo_napisy.get()
    uzyj_wlasnej_nazwy = var_wlasna_nazwa.get()
    szablon_nazwy = var_szablon_nazwy.get()
    katalog_docelowy = sciezka_zapisu.get()

    docelowa_wysokosc = None
    m_wys = re.search(r'(\d+)p', wybrana_jakosc)
    if m_wys:
        docelowa_wysokosc = int(m_wys.group(1))

    format_wideo = buduj_format_ytdlp(typ_pobierania, docelowa_wysokosc)
    baza_czasu = time.time_ns()
    sufiks_bez_licznika = 0
    ma_znacznik_licznika = uzyj_wlasnej_nazwy and ("%N%" in szablon_nazwy)

    for idx, url in enumerate(urls):
        przypisany_numer = None
        przypisana_nazwa = None

        if uzyj_wlasnej_nazwy:
            if ma_znacznik_licznika:
                with lock:
                    akt_szer = licznik_szerokosc
                przypisany_numer = zarezerwuj_kolejny_numer()
                przypisana_nazwa = zbuduj_bezpieczna_nazwe_pliku(szablon_nazwy, przypisany_numer, 0, akt_szer)
            else:
                przypisana_nazwa = zbuduj_bezpieczna_nazwe_pliku(szablon_nazwy, None, sufiks_bez_licznika)
                sufiks_bez_licznika += 1

        wstepny_tytul = None
        with lock:
            cached = cache_info_ytdlp.get(url)
            if cached and isinstance(cached.get("info"), dict):
                wstepny_tytul = cached["info"].get("title")
            if not wstepny_tytul:
                cached_spec = cache_meta_specjalne.get(url)
                if cached_spec and isinstance(cached_spec.get("data"), dict):
                    wstepny_tytul = cached_spec["data"].get("title")

        zad = ZadaniePobierania(
            zadanie_id=f"{baza_czasu}_{idx}",
            url=url,
            format_wideo=format_wideo,
            target_height=docelowa_wysokosc,
            selected_quality=wybrana_jakosc,
            katalog=katalog_docelowy,
            typ=typ_pobierania,
            retro_mode=tryb_retro,
            burn_subs=tryb_burn,
            ogladajanime=tryb_ogladajanime,
            sub_mode=tryb_napisow,
            sub_langs=pobierz_jezyki_z_ustawienia(tryb_napisow),
            custom_name_enabled=uzyj_wlasnej_nazwy,
            assigned_number=przypisany_numer,
            assigned_filename=przypisana_nazwa,
            initial_title=wstepny_tytul,
            playlist_url=wyciagnij_url_playlisty(url),
            from_iframe=byl_iframe,
            keep_original=tryb_zachowaj_oryginal,
            szablon_nazwy=szablon_nazwy
        )
        zarejestruj_i_kolejkuj_zadanie(zad)

    if ma_znacznik_licznika:
        odswiez_podglad_licznika()
        zapisz_ustawienia()

    pole_linkow.delete("1.0", "end")
    wyczysc_podglad_linku()

def zarzadca_kolejki():
    global aktywne_pobierania, w_kolejce, aktywne_wypalania, _ostatni_start_zadania_mono
    while True:
        do_wyczyszczenia_temp = []
        odswiez_licznik_ui = False
        czekam_na_opoznienie = False

        with lock:
            if not kolejka_zadan.empty():
                try:
                    limit = int(ui_state.get("limit", "3"))
                except (ValueError, TypeError):
                    limit = 1

                nastepne = kolejka_zadan.queue[0]
                if nastepne.cancel_requested.is_set():
                    kolejka_zadan.get()
                    w_kolejce = max(0, w_kolejce - 1)
                    nastepne.status = "cancelled"
                    nastepne.status_text = "Anulowano"
                    nastepne.touch()
                    do_wyczyszczenia_temp.append(nastepne.id)
                    if nastepne.assigned_number is not None:
                        if zwolnij_numer_licznika(nastepne.assigned_number):
                            odswiez_licznik_ui = True
                        nastepne.assigned_number = None
                elif nastepne.pause_requested.is_set():
                    kolejka_zadan.get()
                    w_kolejce = max(0, w_kolejce - 1)
                    nastepne.status = "paused"
                    nastepne.status_text = "Wstrzymano"
                    nastepne.touch()
                else:
                    is_next_heavy = nastepne.burn_subs or nastepne.ogladajanime
                    if is_next_heavy or aktywne_wypalania > 0:
                        limit = 1

                    if aktywne_pobierania < limit:
                        opoz_aktywne = bool(ui_state.get("opoznienie_aktywne", False))
                        opoz_sek = parsuj_opoznienie_sekundy(ui_state.get("opoznienie_sekundy", "0")) if opoz_aktywne else 0.0
                        ref_czas = max(_ostatni_start_zadania_mono, _ostatni_koniec_zadania_mono)
                        teraz_mono = time.monotonic()

                        if (
                            opoz_aktywne
                            and opoz_sek > 0.0
                            and ref_czas > 0.0
                            and not nastepne.local_convert_path
                            and (teraz_mono - ref_czas) < opoz_sek
                        ):
                            pozostalo_s = max(0.1, opoz_sek - (teraz_mono - ref_czas))
                            nowy_txt = f"Oczekiwanie na start ({pozostalo_s:.1f} s)..."
                            if nastepne.status_text != nowy_txt:
                                nastepne.status = "queued"
                                nastepne.status_text = nowy_txt
                                nastepne.touch()
                            czekam_na_opoznienie = True
                        else:
                            zadanie = kolejka_zadan.get()
                            aktywne_pobierania += 1
                            w_kolejce = max(0, w_kolejce - 1)
                            if zadanie.burn_subs or zadanie.ogladajanime:
                                aktywne_wypalania += 1
                            if not zadanie.local_convert_path:
                                _ostatni_start_zadania_mono = teraz_mono

                            threading.Thread(target=proces_pobierania, args=(zadanie,), daemon=True).start()

        for zid in do_wyczyszczenia_temp:
            wyczysc_katalog_temp_zadania(zid)
        if odswiez_licznik_ui:
            try:
                okno.after(0, odswiez_podglad_licznika)
            except Exception:
                pass
            zapisz_ustawienia()

        time.sleep(0.05 if czekam_na_opoznienie else 0.25)

def _zbuduj_opener_z_ciasteczkami():
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    return opener, cj

def _odkoduj_napis_json(raw_str):
    if not raw_str:
        return ""
    try:
        return json.loads(f'"{raw_str}"')
    except Exception:
        return html.unescape(raw_str.replace("\\/", "/"))

def _zamknij_chrome_bezpiecznie(driver, service=None):
    if not driver:
        return
    def _killer():
        pid = None
        try:
            if service and getattr(service, "process", None):
                pid = service.process.pid
        except Exception:
            pass
        try:
            driver.quit()
        except Exception:
            pass
        if pid and os.name == 'nt':
            try:
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(pid)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=0x08000000,
                    timeout=3
                )
            except Exception:
                pass
    threading.Thread(target=_killer, daemon=True).start()

def _utworz_chrome_z_logami_sieci(headless=True):
    chrome_options = Options()
    chrome_options.page_load_strategy = 'eager'
    if headless:
        chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--window-size=1280,720")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-background-networking")
    chrome_options.add_argument("--mute-audio")
    chrome_options.add_argument("--autoplay-policy=no-user-gesture-required")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument(f"user-agent={DEFAULT_USER_AGENT}")
    chrome_options.add_experimental_option('excludeSwitches', ['enable-logging', 'enable-automation'])
    chrome_options.set_capability("goog:loggingPrefs", {"performance": "ALL"})

    service = Service()
    if os.name == 'nt':
        service.creation_flags = 0x08000000

    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.set_page_load_timeout(12)
    return driver, service

def _wyciagnij_strumienie_z_logow_cdp(driver):
    hls_url = None
    dash_url = None
    mp4_map = {}
    referer_found = None
    try:
        logs = driver.get_log("performance")
    except Exception:
        return mp4_map, hls_url, dash_url, referer_found

    for entry in logs:
        try:
            msg = json.loads(entry.get("message", "{}")).get("message", {})
            if msg.get("method") != "Network.requestWillBeSent":
                continue
            params = msg.get("params", {})
            req = params.get("request", {})
            r_url = str(req.get("url", ""))
            if not r_url.startswith("http"):
                continue
            low = r_url.lower()
            headers = req.get("headers") or {}
            ref = headers.get("Referer") or headers.get("referer")

            if ".m3u8" in low and not hls_url:
                hls_url = r_url
                if ref:
                    referer_found = ref
            elif ".mpd" in low and not dash_url:
                dash_url = r_url
                if ref:
                    referer_found = ref
            elif (".mp4" in low or ".webm" in low) and "preview" not in low and "thumb" not in low:
                m_q = re.search(r'(?:type=|res=|quality=|/|_|-)(2160|1440|1080|720|480|360|240|144)p?', low)
                q_key = int(m_q.group(1)) if m_q else 720
                mp4_map[q_key] = r_url
                if ref and not referer_found:
                    referer_found = ref
        except Exception:
            continue
    return mp4_map, hls_url, dash_url, referer_found

def _wyciagnij_vk_z_tekstu(raw_text, domyslny_tytul):
    if not raw_text:
        return None

    unescaped_slashes = raw_text.replace("\\/", "/")
    unescaped_quotes = unescaped_slashes.replace('\\"', '"')
    kandydaci_tekstu = [raw_text, unescaped_slashes, unescaped_quotes]

    strumienie = {}
    hls_url = None
    dash_url = None
    tytul = None
    poster = None
    duration = None

    decoder = json.JSONDecoder()
    for txt in kandydaci_tekstu:
        for marker in ('"params":', 'playerParams', '"url1080":', '"url720":', '"url480":', '"url360":', '"hls":'):
            start_pos = 0
            while True:
                idx = txt.find(marker, start_pos)
                if idx == -1:
                    break
                start_pos = idx + len(marker)
                brace_pos = txt.rfind("{", max(0, idx - 500), idx + 1)
                if brace_pos == -1:
                    brace_pos = txt.find("{", idx)
                if brace_pos == -1:
                    continue
                try:
                    obj, _ = decoder.raw_decode(txt, brace_pos)
                    if isinstance(obj, dict):
                        params_obj = obj
                        if isinstance(obj.get("params"), list) and obj["params"] and isinstance(obj["params"][0], dict):
                            params_obj = obj["params"][0]
                        for q_val in (2160, 1440, 1080, 720, 480, 360, 240, 144):
                            s_url = params_obj.get(f"url{q_val}")
                            if isinstance(s_url, str) and s_url.startswith("http"):
                                strumienie[q_val] = s_url
                        if not hls_url:
                            h_cand = params_obj.get("hls") or params_obj.get("hls_ondemand") or params_obj.get("hls_live")
                            if isinstance(h_cand, str) and h_cand.startswith("http"):
                                hls_url = h_cand
                        if not dash_url:
                            d_cand = params_obj.get("dash_sep") or params_obj.get("dash_uni")
                            if isinstance(d_cand, str) and d_cand.startswith("http"):
                                dash_url = d_cand
                        if not tytul and params_obj.get("md_title"):
                            tytul = str(params_obj.get("md_title"))
                        if not poster and params_obj.get("jpg"):
                            poster = str(params_obj.get("jpg"))
                        if not duration and params_obj.get("duration"):
                            duration = params_obj.get("duration")
                except Exception:
                    pass
            if strumienie or hls_url or dash_url:
                break
        if strumienie or hls_url or dash_url:
            break

    if not strumienie and not hls_url and not dash_url:
        for m_q in re.finditer(r'"url(2160|1440|1080|720|480|360|240|144)"\s*:\s*"(https?://[^"]+)"', unescaped_quotes):
            q_num = int(m_q.group(1))
            s_url = _odkoduj_napis_json(m_q.group(2))
            if s_url.startswith("http"):
                strumienie[q_num] = s_url

        m_hls = re.search(r'"(?:hls|hls_ondemand|hls_live)"\s*:\s*"(https?://[^"]+)"', unescaped_quotes)
        if m_hls:
            hls_url = _odkoduj_napis_json(m_hls.group(1))

        m_dash = re.search(r'"(?:dash_sep|dash_uni)"\s*:\s*"(https?://[^"]+)"', unescaped_quotes)
        if m_dash:
            dash_url = _odkoduj_napis_json(m_dash.group(1))

    if not strumienie and not hls_url and not dash_url:
        for m_src in re.finditer(r'<source\b[^>]+src=["\'](https?://[^"\']+\.mp4[^"\']*)["\']', unescaped_quotes, re.IGNORECASE):
            s_url = html.unescape(m_src.group(1))
            m_q = re.search(r'(2160|1440|1080|720|480|360|240|144)\.mp4', s_url)
            q_num = int(m_q.group(1)) if m_q else 720
            strumienie[q_num] = s_url

    if not tytul:
        m_t = re.search(r'"md_title"\s*:\s*"((?:[^"\\]|\\.)*)"', unescaped_quotes)
        if m_t:
            tytul = _odkoduj_napis_json(m_t.group(1))
        else:
            m_og = re.search(r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']', raw_text, re.IGNORECASE)
            if m_og:
                tytul = html.unescape(m_og.group(1))
            else:
                m_tit = re.search(r'<title[^>]*>(.*?)</title>', raw_text, re.IGNORECASE | re.DOTALL)
                if m_tit:
                    cand_tit = html.unescape(re.sub(r'\s+', ' ', m_tit.group(1))).strip()
                    if cand_tit and "VK" not in cand_tit and "ВКонтакте" not in cand_tit:
                        tytul = cand_tit

    if not poster:
        m_j = re.search(r'"jpg"\s*:\s*"(https?://[^"]+)"', unescaped_quotes)
        if m_j:
            poster = _odkoduj_napis_json(m_j.group(1))
        else:
            m_ogi = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']', raw_text, re.IGNORECASE)
            if m_ogi:
                poster = html.unescape(m_ogi.group(1))

    if not duration:
        m_d = re.search(r'"duration"\s*:\s*(\d+)', unescaped_quotes)
        if m_d:
            duration = int(m_d.group(1))

    if not strumienie and not hls_url and not dash_url:
        return None

    bezpieczny_tytul = re.sub(r'[\\/*?:"<>|]', "", html.unescape(str(tytul or domyslny_tytul))).strip() or domyslny_tytul
    return {
        "title": bezpieczny_tytul,
        "thumbnail": poster,
        "duration": duration,
        "streams_by_height": strumienie,
        "hls_url": hls_url,
        "dash_url": dash_url
    }

def _pobierz_vk_przez_selenium(target_url, domyslny_tytul):
    if not HAS_SELENIUM:
        return None

    if not _selenium_semaphore.acquire(timeout=20):
        return None

    driver = None
    service = None
    try:
        driver, service = _utworz_chrome_z_logami_sieci(headless=True)
        driver.get(target_url)

        start_ts = time.time()
        kliknieto_przycisk = False
        kliknieto_play = False
        while time.time() - start_ts < 11:
            try:
                js_pp = driver.execute_script(
                    "try { return window.playerParams ? JSON.stringify(window.playerParams) : null; } catch(e) { return null; }"
                )
                if js_pp:
                    wynik_js = _wyciagnij_vk_z_tekstu(js_pp, domyslny_tytul)
                    if wynik_js:
                        return wynik_js
            except Exception:
                pass

            src = driver.page_source or ""
            wynik_html = _wyciagnij_vk_z_tekstu(src, domyslny_tytul)
            if wynik_html:
                return wynik_html

            mp4_cdp, hls_cdp, dash_cdp, ref_cdp = _wyciagnij_strumienie_z_logow_cdp(driver)
            if mp4_cdp or hls_cdp or dash_cdp:
                tit_page = re.sub(r'[\\/*?:"<>|]', "", driver.title or "").strip() or domyslny_tytul
                return {
                    "title": tit_page,
                    "thumbnail": None,
                    "duration": None,
                    "streams_by_height": mp4_cdp,
                    "hls_url": hls_cdp,
                    "dash_url": dash_cdp,
                    "referer": ref_cdp or "https://vkvideo.ru/"
                }

            if not kliknieto_przycisk and ("не робот" in src or "not a robot" in src.lower()):
                try:
                    btns = driver.find_elements(By.TAG_NAME, "button")
                    for b in btns:
                        if b.is_displayed():
                            b.click()
                            kliknieto_przycisk = True
                            break
                except Exception:
                    pass
            elif not kliknieto_play and (time.time() - start_ts > 2.5):
                try:
                    driver.execute_script(
                        "var v = document.querySelector('video'); if (v) { v.muted=true; v.play().catch(()=>{}); }"
                        "var b = document.querySelector('[class*=\"play\"], button'); if (b) b.click();"
                    )
                    kliknieto_play = True
                except Exception:
                    pass

            if "Автор ограничил доступ" in src or "ограничил доступ" in src:
                break
            time.sleep(0.6)
    except Exception:
        return None
    finally:
        _zamknij_chrome_bezpiecznie(driver, service)
        _selenium_semaphore.release()
    return None

def pobierz_dane_vk(url, allow_selenium=True):
    czysty_url = html.unescape(url.strip())
    if czysty_url.startswith("//"):
        czysty_url = "https:" + czysty_url

    teraz = time.time()
    czeka_na_inny = False
    ev = None

    with lock:
        wpis_cache = cache_meta_specjalne.get(czysty_url)
        if wpis_cache and (teraz - wpis_cache["ts"] < 120):
            return wpis_cache["data"]

        if czysty_url in cache_meta_inflight:
            ev = cache_meta_inflight[czysty_url]
            czeka_na_inny = True
        else:
            ev = threading.Event()
            cache_meta_inflight[czysty_url] = ev

    if czeka_na_inny:
        ev.wait(timeout=22)
        with lock:
            wpis_cache = cache_meta_specjalne.get(czysty_url)
            if wpis_cache and (time.time() - wpis_cache["ts"] < 120):
                return wpis_cache["data"]

    try:
        parsed = urlparse(czysty_url)
        qs = parse_qs(parsed.query)

        oid = None
        vid = None
        v_hash = qs.get('hash', [None])[0] or qs.get('list', [None])[0]
        if v_hash:
            v_hash = v_hash.strip()

        if 'oid' in qs and 'id' in qs:
            oid = qs['oid'][0].strip()
            vid = qs['id'][0].strip()
        else:
            m = re.search(r'(?:vkvideo\.ru|vk\.com|vk\.ru)/(?:video|clip)(-?\d+)_(\d+)', czysty_url, re.IGNORECASE)
            if not m:
                m = re.search(r'[?&]z=(?:video|clip)(-?\d+_\d+)', czysty_url, re.IGNORECASE)
            if m:
                oid, vid = m.group(1), m.group(2)

        if not oid or not vid:
            raise Exception("Nieprawidłowy format linku VK Video.")

        domyslny_tytul = f"VK_Video_{oid}_{vid}"
        opener, _ = _zbuduj_opener_z_ciasteczkami()

        def _pobierz_strone(target, referer=None, post_data=None, ajax=False, mobile=False, is_iframe=False):
            headers = {
                "User-Agent": MOBILE_USER_AGENT if mobile else DEFAULT_USER_AGENT,
                "Accept": "*/*" if ajax else "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "ru-RU,ru;q=0.9,pl-PL;q=0.8,en-US;q=0.7",
            }
            if is_iframe:
                headers["Sec-Fetch-Dest"] = "iframe"
                headers["Sec-Fetch-Mode"] = "navigate"
                headers["Sec-Fetch-Site"] = "cross-site"
            if referer:
                headers["Referer"] = referer
            if ajax:
                headers["X-Requested-With"] = "XMLHttpRequest"
                headers["Content-Type"] = "application/x-www-form-urlencoded"
            req = urllib.request.Request(target, data=post_data, headers=headers)
            with opener.open(req, timeout=8) as resp:
                return resp.read().decode("utf-8", errors="replace")

        widziano_antybot = False
        widziano_ograniczenie = False

        def _sprawdz_flagi_bledu(html_txt):
            nonlocal widziano_antybot, widziano_ograniczenie
            if not html_txt:
                return
            if "Проверяем, что вы не робот" in html_txt or "not a robot" in html_txt.lower():
                widziano_antybot = True
            if "Автор ограничил доступ" in html_txt or "ограничил доступ" in html_txt:
                widziano_ograniczenie = True

        def _zapisz_i_zwroc(wynik_dict, referer_used):
            wynik_dict["referer"] = referer_used
            with lock:
                cache_meta_specjalne[czysty_url] = {"ts": time.time(), "data": wynik_dict}
            return wynik_dict

        if v_hash:
            ext_qs = urlencode({"oid": oid, "id": vid, "hash": v_hash})
            for host_ext in ("https://vkvideo.ru", "https://vk.com"):
                try:
                    strona_ext = _pobierz_strone(f"{host_ext}/video_ext.php?{ext_qs}", is_iframe=True)
                    _sprawdz_flagi_bledu(strona_ext)
                    dane = _wyciagnij_vk_z_tekstu(strona_ext, domyslny_tytul)
                    if dane:
                        return _zapisz_i_zwroc(dane, f"{host_ext}/")
                except Exception:
                    pass

        mob_query = f"?{urlencode({'list': v_hash})}" if v_hash else ""
        for mob_host in ("https://m.vk.com", "https://m.vkvideo.ru"):
            try:
                strona_mob = _pobierz_strone(
                    f"{mob_host}/video{oid}_{vid}{mob_query}",
                    referer=f"{mob_host}/",
                    mobile=True
                )
                _sprawdz_flagi_bledu(strona_mob)
                dane = _wyciagnij_vk_z_tekstu(strona_mob, domyslny_tytul)
                if dane:
                    return _zapisz_i_zwroc(dane, f"{mob_host}/")
            except Exception:
                pass

        al_params = {
            "act": "show",
            "al": "1",
            "autoplay": "1",
            "is_ext": "1",
            "module": "direct",
            "oid": oid,
            "id": vid,
            "video": f"{oid}_{vid}"
        }
        if v_hash:
            al_params["hash"] = v_hash
            al_params["list"] = v_hash
        post_bytes = urlencode(al_params).encode("utf-8")

        for host_al in ("https://vkvideo.ru", "https://vk.com"):
            try:
                odp_al = _pobierz_strone(
                    f"{host_al}/al_video.php?act=show",
                    referer=f"{host_al}/video_ext.php?oid={oid}&id={vid}" + (f"&hash={v_hash}" if v_hash else ""),
                    post_data=post_bytes,
                    ajax=True
                )
                _sprawdz_flagi_bledu(odp_al)
                dane = _wyciagnij_vk_z_tekstu(odp_al, domyslny_tytul)
                if dane:
                    return _zapisz_i_zwroc(dane, f"{host_al}/")
            except Exception:
                pass

        page_url = f"https://vkvideo.ru/video{oid}_{vid}{mob_query}"
        try:
            strona_vid = _pobierz_strone(page_url, referer="https://vkvideo.ru/")
            _sprawdz_flagi_bledu(strona_vid)
            dane = _wyciagnij_vk_z_tekstu(strona_vid, domyslny_tytul)
            if dane:
                return _zapisz_i_zwroc(dane, "https://vkvideo.ru/")
        except Exception:
            pass

        try:
            vk_ytdlp_url = (
                f"https://vkvideo.ru/video_ext.php?{urlencode({'oid': oid, 'id': vid, 'hash': v_hash})}"
                if v_hash else f"https://vkvideo.ru/video{oid}_{vid}"
            )
            info_yt = pobierz_z_cache_lub_ytdlp(vk_ytdlp_url, allow_vk=True)
            if info_yt and (info_yt.get("formats") or info_yt.get("url")):
                strumienie_yt = {}
                hls_yt = None
                for f in info_yt.get("formats") or []:
                    f_url = f.get("url")
                    if not f_url:
                        continue
                    if ".m3u8" in f_url.lower() and not hls_yt:
                        hls_yt = f_url
                    h_val = f.get("height")
                    if h_val and f.get("vcodec") != "none":
                        strumienie_yt[int(h_val)] = f_url
                if not strumienie_yt and not hls_yt and info_yt.get("url"):
                    hls_yt = info_yt["url"]
                if strumienie_yt or hls_yt:
                    tit_yt = re.sub(r'[\\/*?:"<>|]', "", str(info_yt.get("title") or domyslny_tytul)).strip() or domyslny_tytul
                    return _zapisz_i_zwroc({
                        "title": tit_yt,
                        "thumbnail": info_yt.get("thumbnail"),
                        "duration": info_yt.get("duration"),
                        "streams_by_height": strumienie_yt,
                        "hls_url": hls_yt,
                        "dash_url": None
                    }, "https://vkvideo.ru/")
        except Exception:
            pass

        if allow_selenium:
            selenium_cel = (
                f"https://vkvideo.ru/video_ext.php?{urlencode({'oid': oid, 'id': vid, 'hash': v_hash})}"
                if v_hash else page_url
            )
            dane_sel = _pobierz_vk_przez_selenium(selenium_cel, domyslny_tytul)
            if dane_sel:
                return _zapisz_i_zwroc(dane_sel, dane_sel.get("referer") or "https://vkvideo.ru/")

        if widziano_ograniczenie and not v_hash:
            raise Exception("Autor ograniczył dostęp do filmu w VK. Wklej kod <iframe> (z parametrem &hash=...).")
        if widziano_antybot:
            raise Exception("VK zablokował połączenie ekranem anty-bot. Spróbuj ponownie za chwilę.")
        raise Exception("Nie udało się odczytać strumienia z VK Video (film może być prywatny lub usunięty).")
    finally:
        with lock:
            popped = cache_meta_inflight.pop(czysty_url, None)
            if popped:
                popped.set()

def pobierz_dane_uniwersalny_embed(embed_url, allow_selenium=True):
    czysty_url = html.unescape(embed_url.strip())
    if czysty_url.startswith("//"):
        czysty_url = "https:" + czysty_url

    teraz = time.time()
    czeka_na_inny = False
    ev = None

    with lock:
        wpis_cache = cache_meta_specjalne.get(czysty_url)
        if wpis_cache and (teraz - wpis_cache["ts"] < 120):
            return wpis_cache["data"]

        if czysty_url in cache_meta_inflight:
            ev = cache_meta_inflight[czysty_url]
            czeka_na_inny = True
        else:
            ev = threading.Event()
            cache_meta_inflight[czysty_url] = ev

    if czeka_na_inny:
        ev.wait(timeout=22)
        with lock:
            wpis_cache = cache_meta_specjalne.get(czysty_url)
            if wpis_cache and (time.time() - wpis_cache["ts"] < 120):
                return wpis_cache["data"]

    try:
        parsed = urlparse(czysty_url)
        origin_ref = f"{parsed.scheme}://{parsed.netloc}/" if parsed.scheme and parsed.netloc else czysty_url
        opener, _ = _zbuduj_opener_z_ciasteczkami()

        def _skanuj_html_embeda(html_str, base_url):
            if not html_str:
                return None, None, None, None
            odkodowany = html.unescape(html_str.replace("\\/", "/"))

            m_tit = re.search(r'<title[^>]*>(.*?)</title>', odkodowany, re.IGNORECASE | re.DOTALL)
            tytul = html.unescape(re.sub(r'\s+', ' ', m_tit.group(1))).strip() if m_tit else ""
            if not tytul or len(tytul) < 2:
                tytul = parsed.netloc or "Embed_Video"
            tytul = re.sub(r'[\\/*?:"<>|]', "", tytul).strip() or "Embed_Video"

            m_poster = re.search(
                r'(?:poster|image|thumb(?:nail)?)\s*[:=]\s*["\'](https?://[^"\']+\.(?:jpg|jpeg|png|webp)[^"\']*)["\']',
                odkodowany,
                re.IGNORECASE
            )
            poster = m_poster.group(1) if m_poster else None

            hls_znalezione = None
            mp4_znalezione = {}

            for m_s in re.finditer(r'["\']((?:https?:)?//[^"\'\s<>]+\.m3u8(?:\?[^"\'\s<>]*)?)["\']', odkodowany, re.IGNORECASE):
                kand = m_s.group(1)
                if kand.startswith("//"):
                    kand = "https:" + kand
                hls_znalezione = urljoin(base_url, kand)
                break

            for m_v in re.finditer(r'["\']((?:https?:)?//[^"\'\s<>]+\.(?:mp4|webm)(?:\?[^"\'\s<>]*)?)["\']', odkodowany, re.IGNORECASE):
                kand = m_v.group(1)
                if kand.startswith("//"):
                    kand = "https:" + kand
                full_v = urljoin(base_url, kand)
                m_q = re.search(r'(2160|1440|1080|720|480|360|240|144)p?', full_v)
                q_key = int(m_q.group(1)) if m_q else 720
                mp4_znalezione[q_key] = full_v

            if not hls_znalezione and not mp4_znalezione:
                for m_tag in re.finditer(r'<(?:video|source)\b[^>]+src\s*=\s*["\']([^"\']+)["\']', odkodowany, re.IGNORECASE):
                    src_v = urljoin(base_url, m_tag.group(1).strip())
                    if src_v.startswith("http"):
                        if ".m3u8" in src_v.lower():
                            hls_znalezione = src_v
                        else:
                            mp4_znalezione[720] = src_v
                        break

            return tytul, poster, mp4_znalezione, hls_znalezione

        tytul_res = None
        poster_res = None
        mp4_res = {}
        hls_res = None

        try:
            req = urllib.request.Request(czysty_url, headers={
                "User-Agent": DEFAULT_USER_AGENT,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "pl-PL,pl;q=0.9,en-US;q=0.8,en;q=0.7",
                "Referer": origin_ref,
                "Sec-Fetch-Dest": "iframe",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-Site": "cross-site",
            })
            with opener.open(req, timeout=10) as resp:
                final_url = resp.geturl() or czysty_url
                strona_emb = resp.read().decode("utf-8", errors="replace")

            tytul_res, poster_res, mp4_res, hls_res = _skanuj_html_embeda(strona_emb, final_url)

            if not hls_res and not mp4_res:
                nested = parsuj_liste_linkow(strona_emb)
                for n_url in nested:
                    if n_url != czysty_url and n_url.startswith("http"):
                        req_n = urllib.request.Request(n_url, headers={
                            "User-Agent": DEFAULT_USER_AGENT,
                            "Referer": final_url
                        })
                        with opener.open(req_n, timeout=8) as resp_n:
                            strona_n = resp_n.read().decode("utf-8", errors="replace")
                        t2, p2, m2, h2 = _skanuj_html_embeda(strona_n, n_url)
                        if m2 or h2:
                            tytul_res = tytul_res or t2
                            poster_res = poster_res or p2
                            mp4_res, hls_res = m2, h2
                            origin_ref = n_url
                            break
        except Exception:
            pass

        if not hls_res and not mp4_res and HAS_SELENIUM and allow_selenium:
            if _selenium_semaphore.acquire(timeout=20):
                driver = None
                service = None
                try:
                    driver, service = _utworz_chrome_z_logami_sieci(headless=True)
                    driver.get(czysty_url)

                    start_t = time.time()
                    kliknieto_play = False
                    while time.time() - start_t < 10:
                        mp4_cdp, hls_cdp, _, ref_cdp = _wyciagnij_strumienie_z_logow_cdp(driver)
                        if mp4_cdp or hls_cdp:
                            mp4_res.update(mp4_cdp)
                            if hls_cdp:
                                hls_res = hls_cdp
                            if ref_cdp:
                                origin_ref = ref_cdp

                        if not hls_res and not mp4_res:
                            try:
                                v_src = driver.execute_script(
                                    "var v = document.querySelector('video'); return v ? (v.currentSrc || v.src) : null;"
                                )
                                if v_src and str(v_src).startswith("http"):
                                    if ".m3u8" in str(v_src).lower():
                                        hls_res = str(v_src)
                                    else:
                                        mp4_res[720] = str(v_src)
                            except Exception:
                                pass

                        if hls_res or mp4_res:
                            if not tytul_res:
                                tytul_res = re.sub(r'[\\/*?:"<>|]', "", driver.title or "").strip() or "Embed_Video"
                            break

                        if not kliknieto_play and (time.time() - start_t > 2.0):
                            try:
                                driver.execute_script(
                                    "var v = document.querySelector('video'); if (v) { v.muted=true; v.play().catch(()=>{}); }"
                                    "var b = document.querySelector('[class*=\"play\"], .vjs-big-play-button, .plyr__control--overlaid, button'); if (b) b.click();"
                                )
                                kliknieto_play = True
                            except Exception:
                                pass

                        time.sleep(0.7)
                except Exception:
                    pass
                finally:
                    _zamknij_chrome_bezpiecznie(driver, service)
                    _selenium_semaphore.release()

        if not hls_res and not mp4_res:
            raise Exception("Nie znaleziono strumienia wideo wewnątrz osadzonego <iframe>.")

        wynik = {
            "title": tytul_res or "Embed_Video",
            "thumbnail": poster_res,
            "duration": None,
            "streams_by_height": mp4_res,
            "hls_url": hls_res,
            "dash_url": None,
            "referer": origin_ref
        }
        with lock:
            cache_meta_specjalne[czysty_url] = {"ts": time.time(), "data": wynik}
        return wynik
    finally:
        with lock:
            popped = cache_meta_inflight.pop(czysty_url, None)
            if popped:
                popped.set()

def pobierz_dane_okru(url):
    norm_url = re.sub(r'https?://m\.(ok\.ru|odnoklassniki\.ru)', r'https://\1', url.strip(), flags=re.IGNORECASE)
    req = urllib.request.Request(norm_url, headers={
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept-Language": "pl-PL,pl;q=0.9,en;q=0.8",
        "Referer": "https://ok.ru/"
    })
    with urllib.request.urlopen(req, timeout=20) as resp:
        strona = resp.read().decode("utf-8", errors="replace")

    opcje_matches = re.findall(r'data-options="([^"]+)"', strona)
    metadata = None
    for raw_opt in opcje_matches:
        unescaped = html.unescape(raw_opt)
        if "flashvars" not in unescaped:
            continue
        try:
            opt_json = json.loads(unescaped)
            fv = opt_json.get("flashvars")
            if isinstance(fv, str):
                fv = json.loads(fv)
            if isinstance(fv, dict) and "metadata" in fv:
                md = fv["metadata"]
                if isinstance(md, str):
                    md = json.loads(md)
                if isinstance(md, dict):
                    metadata = md
                    break
        except Exception:
            continue

    if not metadata:
        raise Exception("Nie udało się odczytać metadanych filmu z OK.ru (film może być prywatny lub usunięty).")

    mapa_jakosci = {
        "ultra": 2160,
        "quad": 1440,
        "full": 1080,
        "hd": 720,
        "sd": 480,
        "low": 360,
        "lowest": 240,
        "mobile": 144,
    }

    strumienie = {}
    for item in metadata.get("videos") or []:
        if not isinstance(item, dict):
            continue
        nazwa_jakosci = str(item.get("name") or "").lower().strip()
        stream_url = item.get("url")
        if stream_url and nazwa_jakosci in mapa_jakosci:
            strumienie[mapa_jakosci[nazwa_jakosci]] = stream_url

    movie_info = metadata.get("movie") if isinstance(metadata.get("movie"), dict) else {}
    tytul = movie_info.get("title") or "OK_Video"
    tytul = re.sub(r'[\\/*?:"<>|]', "", str(tytul)).strip() or "OK_Video"
    poster = movie_info.get("poster")
    duration = movie_info.get("duration")
    hls_url = metadata.get("hlsManifestUrl") or metadata.get("ondemandHls")

    if not strumienie and not hls_url:
        raise Exception("Brak dostępnych strumieni wideo na stronie OK.ru.")

    return {
        "title": tytul,
        "thumbnail": poster,
        "duration": duration,
        "streams_by_height": strumienie,
        "hls_url": hls_url,
        "dash_url": None,
        "referer": "https://ok.ru/"
    }

def mega_base64_decode(data):
    data += '=' * ((4 - len(data) % 4) % 4)
    return base64.urlsafe_b64decode(data)

def odszyfruj_atrybuty_mega(enc_attr, k):
    attr_bytes = mega_base64_decode(enc_attr)
    if HAS_MEGA_CRYPTO == "pycryptodome":
        cipher = MegaAES.new(k, MegaAES.MODE_CBC, iv=b'\x00' * 16)
        dec = cipher.decrypt(attr_bytes)
    elif HAS_MEGA_CRYPTO == "cryptography":
        cipher = CryptoCipher(CryptoAlgorithms.AES(k), CryptoModes.CBC(b'\x00' * 16))
        decryptor = cipher.decryptor()
        dec = decryptor.update(attr_bytes) + decryptor.finalize()
    else:
        aes = PurePythonAES128(k)
        dec = aes.decrypt_cbc(attr_bytes, iv=b'\x00' * 16)

    dec = dec.rstrip(b'\x00')
    if dec.startswith(b'MEGA'):
        meta = json.loads(dec[4:].decode('utf-8', errors='replace'))
        return meta.get('n', 'mega_plik')
    return 'mega_plik'

def pobierz_metadane_mega(org_url):
    if re.search(r'mega\.(?:co\.)?nz/(?:folder/|#F!)', org_url, re.IGNORECASE):
        raise Exception("Linki do całych folderów Mega.nz nie są obsługiwane.")
    m = re.search(r'mega\.(?:co\.)?nz/(?:file/|#!)([a-zA-Z0-9_-]+)[#!]([a-zA-Z0-9_-]+)', org_url)
    if not m:
        raise Exception("Nieprawidłowy format linku Mega.nz.")

    file_id, file_key = m.group(1), m.group(2)
    key_bytes = mega_base64_decode(file_key)
    if len(key_bytes) < 32:
        raise Exception("Nieprawidłowy klucz pliku Mega.nz.")

    k = bytes(a ^ b for a, b in zip(key_bytes[0:16], key_bytes[16:32]))
    nonce = key_bytes[16:24]

    api_url = "https://g.api.mega.co.nz/cs?id=0"
    payload = json.dumps([{"a": "g", "g": 1, "p": file_id}]).encode("utf-8")
    req_api = urllib.request.Request(api_url, data=payload, headers={
        "Content-Type": "application/json",
        "User-Agent": DEFAULT_USER_AGENT
    })
    with urllib.request.urlopen(req_api, timeout=15) as resp:
        res_data = json.loads(resp.read().decode("utf-8"))

    first = res_data[0]
    if isinstance(first, int) or (isinstance(first, dict) and 'e' in first):
        kod = first if isinstance(first, int) else first.get('e')
        raise Exception(f"Błąd Mega.nz (kod: {kod}).")

    enc_attr = first.get('at', '')
    orig_name = odszyfruj_atrybuty_mega(enc_attr, k) if enc_attr else "mega_plik.mp4"
    return {
        "dl_url": first.get('g'),
        "file_size": int(first.get('s', 0)),
        "orig_name": orig_name,
        "k": k,
        "nonce": nonce
    }

def pobierz_z_mega(zadanie, exe_ffmpeg, katalog_temp, slot_ctx=None):
    org_url = zadanie.url
    katalog = zadanie.katalog
    typ_pobierania = zadanie.typ
    assigned_filename = zadanie.assigned_filename

    with lock:
        zadanie.status = "checking"
        zadanie.status_text = "Łączenie z Mega.nz..."
        zadanie.touch()

    meta = pobierz_metadane_mega(org_url)
    dl_url = meta["dl_url"]
    file_size = meta["file_size"]
    k = meta["k"]
    nonce = meta["nonce"]
    if not dl_url:
        raise Exception("Nie udało się uzyskać bezpośredniego adresu pobierania z Mega.nz.")

    orig_name = re.sub(r'[\\/*?:"<>|]', "", meta["orig_name"]).strip() or "mega_plik.mp4"
    orig_base, orig_ext = os.path.splitext(orig_name)
    if not orig_ext:
        orig_ext = ".mp4"

    tylko_audio = "Tylko Audio" in typ_pobierania
    docelowa_baza = assigned_filename if assigned_filename else orig_base
    doc_ext = ".mp3" if (tylko_audio and orig_ext.lower() != ".mp3") else orig_ext

    akcja_konf, nowa_baza, _ = zapytaj_o_konflikt_pliku(
        zadanie,
        katalog,
        docelowa_baza,
        doc_ext,
        bool(zadanie.ogladajanime and zadanie.keep_original),
        slot_ctx
    )
    zastap_mega = (akcja_konf == "overwrite")
    if akcja_konf == "rename":
        docelowa_baza = nowa_baza
        with lock:
            zadanie.assigned_filename = nowa_baza

    if tylko_audio and orig_ext.lower() != ".mp3":
        tymczasowy_plik = os.path.join(katalog_temp, f"mega_tmp_{zadanie.id}{orig_ext}")
        koncowy_plik = os.path.join(katalog, f"{docelowa_baza}.mp3")
        zapis_sciezka = tymczasowy_plik
    else:
        tymczasowy_plik = os.path.join(katalog_temp, f"mega_part_{zadanie.id}{orig_ext}")
        koncowy_plik = os.path.join(katalog, f"{docelowa_baza}{orig_ext}")
        zapis_sciezka = tymczasowy_plik

    with lock:
        zadanie.title = os.path.basename(koncowy_plik)
        zadanie.status = "downloading"
        zadanie.touch()

    if HAS_MEGA_CRYPTO == "pycryptodome":
        ctr_cipher = MegaAES.new(k, MegaAES.MODE_CTR, nonce=nonce, initial_value=0)
        decrypt_chunk = ctr_cipher.decrypt
    elif HAS_MEGA_CRYPTO == "cryptography":
        ctr_cipher = CryptoCipher(CryptoAlgorithms.AES(k), CryptoModes.CTR(nonce + b'\x00' * 8))
        ctr_dec = ctr_cipher.decryptor()
        decrypt_chunk = ctr_dec.update
    else:
        ctr_cipher = PurePythonMegaCTR(k, nonce)
        decrypt_chunk = ctr_cipher.decrypt

    req_dl = urllib.request.Request(dl_url, headers={
        "User-Agent": DEFAULT_USER_AGENT
    })

    pobrano = 0
    start_ts = time.time()
    ostatnia_aktualizacja = 0

    try:
        with urllib.request.urlopen(req_dl, timeout=30) as stream, open(zapis_sciezka, "wb") as out_f:
            while True:
                if zadanie.cancel_requested.is_set():
                    raise AnulowanoPrzezUzytkownika()
                if zadanie.pause_requested.is_set():
                    raise WstrzymanoPrzezUzytkownika()

                chunk = stream.read(524288)
                if not chunk:
                    break
                out_f.write(decrypt_chunk(chunk))
                pobrano += len(chunk)

                teraz = time.time()
                if teraz - ostatnia_aktualizacja >= 0.25:
                    ostatnia_aktualizacja = teraz
                    elapsed = max(0.01, teraz - start_ts)
                    speed = pobrano / elapsed
                    speed_str = f"{speed / (1024 * 1024):.2f} MiB/s" if speed >= 1024 * 1024 else f"{speed / 1024:.1f} KiB/s"

                    if file_size > 0:
                        proc = min(1.0, pobrano / file_size)
                        pozostalo = int((file_size - pobrano) / max(1.0, speed))
                        eta_str = f"{pozostalo // 60:02d}:{pozostalo % 60:02d}"
                        stat_line = f"{proc * 100:.1f}% • {speed_str} • Pozostało: {eta_str}"
                    else:
                        proc = 0.0
                        stat_line = f"{pobrano / (1024 * 1024):.1f} MB • {speed_str}"

                    with lock:
                        zadanie.progress = proc
                        zadanie.status_text = stat_line
                        zadanie.touch()

        if tylko_audio and orig_ext.lower() != ".mp3" and os.path.exists(zapis_sciezka):
            with lock:
                zadanie.status = "processing"
                zadanie.status_text = "Konwersja do MP3 i przenoszenie..."
                zadanie.touch()
            if zastap_mega and os.path.exists(koncowy_plik):
                try:
                    os.remove(koncowy_plik)
                except Exception:
                    pass
            c_flags = 0x08000000 if os.name == 'nt' else 0
            cmd = [exe_ffmpeg, '-y', '-i', zapis_sciezka, '-vn', '-ab', '192k', koncowy_plik]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=c_flags)
            if os.path.exists(zapis_sciezka):
                os.remove(zapis_sciezka)
            ostatni_wynik = koncowy_plik
        elif os.path.exists(zapis_sciezka):
            ostatni_wynik = koncowy_plik
            if zadanie.ogladajanime and zadanie.keep_original and not tylko_audio:
                with lock:
                    zadanie.status = "processing"
                    zadanie.status_text = "Zapisywanie oryginału..."
                    zadanie.touch()
                if zastap_mega and os.path.exists(koncowy_plik):
                    try:
                        os.remove(koncowy_plik)
                    except Exception:
                        pass
                shutil.move(zapis_sciezka, koncowy_plik)
                baza_konw = os.path.splitext(os.path.basename(koncowy_plik))[0]
                wyjscie_konw = zbuduj_sciezke_konwert(katalog, baza_konw, zastap=zastap_mega)
                konwertuj_wideo_ogladajanime(
                    exe_ffmpeg,
                    koncowy_plik,
                    wyjscie_konw,
                    zadanie,
                    katalog_temp,
                    status_label="Odwracanie kolorów (+ oryginał)..."
                )
                ostatni_wynik = wyjscie_konw
            elif zadanie.ogladajanime and not tylko_audio:
                konwertuj_wideo_ogladajanime(
                    exe_ffmpeg,
                    zapis_sciezka,
                    koncowy_plik,
                    zadanie,
                    katalog_temp,
                    status_label="Odwracanie kolorów (ogladajanime mode)..."
                )
                if os.path.exists(zapis_sciezka):
                    os.remove(zapis_sciezka)
            else:
                with lock:
                    zadanie.status = "processing"
                    zadanie.status_text = "Przenoszenie do folderu zapisu..."
                    zadanie.touch()
                if zastap_mega and os.path.exists(koncowy_plik):
                    try:
                        os.remove(koncowy_plik)
                    except Exception:
                        pass
                shutil.move(zapis_sciezka, koncowy_plik)
        else:
            ostatni_wynik = koncowy_plik

        with lock:
            zadanie.output_path = ostatni_wynik
            zadanie.progress = 1.0
            zadanie.touch()

    except (AnulowanoPrzezUzytkownika, WstrzymanoPrzezUzytkownika):
        if os.path.exists(zapis_sciezka):
            try:
                os.remove(zapis_sciezka)
            except Exception:
                pass
        raise
    except Exception:
        if os.path.exists(zapis_sciezka):
            try:
                os.remove(zapis_sciezka)
            except Exception:
                pass
        raise

def znajdz_ffprobe(exe_ffmpeg):
    nazwa = 'ffprobe.exe' if os.name == 'nt' else 'ffprobe'
    if exe_ffmpeg:
        katalog_bin = os.path.dirname(exe_ffmpeg)
        if katalog_bin:
            kandydat = os.path.join(katalog_bin, nazwa)
            if os.path.exists(kandydat):
                return kandydat
    znaleziony = shutil.which('ffprobe')
    if znaleziony:
        return znaleziony
    return None

def _pobierz_parametry_strumieni_wideo(exe_ffmpeg, sciezka_wideo):
    czas_sek = 0.0
    video_bps = 0
    audio_bps = 0
    total_bps = 0
    audio_codec = ""
    c_flags = 0x08000000 if os.name == 'nt' else 0

    exe_ffprobe = znajdz_ffprobe(exe_ffmpeg)
    if exe_ffprobe:
        try:
            proc_p = subprocess.run(
                [
                    exe_ffprobe, '-v', 'error',
                    '-show_entries', 'format=bit_rate,duration,size:stream=codec_type,codec_name,bit_rate',
                    '-of', 'json',
                    sciezka_wideo
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=c_flags,
                timeout=12
            )
            if proc_p.returncode == 0 and proc_p.stdout:
                dane = json.loads(proc_p.stdout.decode('utf-8', errors='replace'))
                fmt = dane.get('format') or {}
                try:
                    czas_sek = max(czas_sek, float(fmt.get('duration') or 0))
                except Exception:
                    pass
                try:
                    total_bps = max(total_bps, int(float(fmt.get('bit_rate') or 0)))
                except Exception:
                    pass
                if total_bps <= 0 and czas_sek > 0:
                    try:
                        rozmiar = int(fmt.get('size') or 0)
                        if rozmiar > 0:
                            total_bps = int((rozmiar * 8) / czas_sek)
                    except Exception:
                        pass

                for st in (dane.get('streams') or []):
                    stype = st.get('codec_type')
                    try:
                        sbps = int(float(st.get('bit_rate') or 0))
                    except Exception:
                        sbps = 0
                    if stype == 'video' and video_bps <= 0:
                        if sbps > 0:
                            video_bps = sbps
                    elif stype == 'audio':
                        if not audio_codec:
                            audio_codec = (st.get('codec_name') or "").lower()
                        if sbps > 0:
                            audio_bps += sbps
        except Exception:
            pass

    if czas_sek <= 0 or video_bps <= 0:
        try:
            proc = subprocess.run(
                [exe_ffmpeg, '-i', sciezka_wideo],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=c_flags,
                timeout=10
            )
            wyjscie = proc.stderr.decode('utf-8', errors='replace')
            if czas_sek <= 0:
                m = re.search(r'Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)', wyjscie)
                if m:
                    czas_sek = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
            if total_bps <= 0:
                m_tot = re.search(r'Duration:.*?bitrate:\s*(\d+)\s*kb/s', wyjscie)
                if m_tot:
                    total_bps = int(m_tot.group(1)) * 1000
            if video_bps <= 0:
                m_vid = re.search(r'Stream\s+#\d+:\d+.*?Video:.*?,\s*(\d+)\s*kb/s', wyjscie)
                if m_vid:
                    video_bps = int(m_vid.group(1)) * 1000
            if audio_bps <= 0:
                m_aud = re.search(r'Stream\s+#\d+:\d+.*?Audio:\s*([a-zA-Z0-9_]+).*?,\s*(\d+)\s*kb/s', wyjscie)
                if m_aud:
                    if not audio_codec:
                        audio_codec = m_aud.group(1).lower()
                    audio_bps = int(m_aud.group(2)) * 1000
        except Exception:
            pass

    if total_bps <= 0 and czas_sek > 0 and os.path.exists(sciezka_wideo):
        try:
            total_bps = int((os.path.getsize(sciezka_wideo) * 8) / czas_sek)
        except Exception:
            pass

    if video_bps <= 0 and total_bps > 0:
        video_bps = max(0, total_bps - audio_bps)

    return czas_sek, video_bps, audio_bps, total_bps, audio_codec

def _pobierz_czas_trwania_wideo_sek(exe_ffmpeg, sciezka_wideo):
    czas_sek, _, _, _, _ = _pobierz_parametry_strumieni_wideo(exe_ffmpeg, sciezka_wideo)
    return czas_sek

def buduj_parametry_enkodera_wideo(exe_ffmpeg, sciezka_wideo, ext_wyj=".mp4", parametry_info=None):
    if parametry_info is None:
        parametry_info = _pobierz_parametry_strumieni_wideo(exe_ffmpeg, sciezka_wideo)
    _, video_bps, audio_bps, total_bps, audio_codec = parametry_info

    efektywny_video_bps = video_bps if video_bps > 0 else max(0, total_bps - audio_bps)
    if efektywny_video_bps > 0:
        docelowy_bps = max(50_000, int(efektywny_video_bps * 1.05))
        param_v = [
            '-c:v', 'libx264',
            '-pix_fmt', 'yuv420p',
            '-b:v', str(docelowy_bps),
            '-minrate', str(docelowy_bps),
            '-maxrate', str(docelowy_bps),
            '-bufsize', str(docelowy_bps),
            '-x264-params', 'nal-hrd=cbr',
            '-preset', 'veryfast',
        ]
    else:
        param_v = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'veryfast']

    ext_low = (ext_wyj or ".mp4").lower()
    if audio_codec == 'vorbis' and ext_low in ('.mp4', '.m4v', '.mov'):
        docelowy_a_bps = max(192_000, int(audio_bps)) if audio_bps > 0 else 192_000
        param_a = ['-c:a', 'aac', '-b:a', str(docelowy_a_bps)]
    else:
        param_a = ['-c:a', 'copy']

    param_kontener = ['-movflags', '+faststart'] if ext_low in ('.mp4', '.m4v', '.mov') else []
    return param_v, param_a, param_kontener

def konwertuj_wideo_ogladajanime(
    exe_ffmpeg,
    wejscie,
    wyjscie,
    zadanie,
    katalog_temp,
    status_label="Konwersja kolorów (ogladajanime mode)..."
):
    ext_wyj = os.path.splitext(wyjscie)[1] or ".mp4"
    plik_tmp = os.path.join(katalog_temp, f"convert_ogladajanime_{zadanie.id}{ext_wyj}")
    parametry_info = _pobierz_parametry_strumieni_wideo(exe_ffmpeg, wejscie)
    czas_calkowity = parametry_info[0]
    param_v, param_a, param_kontener = buduj_parametry_enkodera_wideo(
        exe_ffmpeg, wejscie, ext_wyj=ext_wyj, parametry_info=parametry_info
    )

    with lock:
        zadanie.status = "processing"
        zadanie.progress = 0.0
        zadanie.status_text = status_label
        zadanie.touch()

    c_flags = 0x08000000 if os.name == 'nt' else 0
    cmd = [
        exe_ffmpeg, '-y', '-i', wejscie,
        '-map', '0:v:0', '-map', '0:a?',
        '-vf', 'negate',
        *param_v,
        *param_a,
        *param_kontener,
        '-progress', 'pipe:1', '-nostats',
        plik_tmp
    ]

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        creationflags=c_flags,
        text=True,
        encoding='utf-8',
        errors='replace'
    )

    ostatni_tick = 0.0
    try:
        if proc.stdout:
            for linia in proc.stdout:
                if zadanie.cancel_requested.is_set():
                    proc.terminate()
                    raise AnulowanoPrzezUzytkownika()

                linia = linia.strip()
                if linia.startswith("out_time_us=") and czas_calkowity > 0:
                    try:
                        us_val = int(linia.split("=", 1)[1])
                        sek_akt = max(0.0, us_val / 1_000_000.0)
                        prog = min(0.99, sek_akt / czas_calkowity)
                        teraz = time.time()
                        if teraz - ostatni_tick >= 0.20:
                            ostatni_tick = teraz
                            with lock:
                                zadanie.progress = prog
                                zadanie.status_text = f"{status_label} {prog * 100:.1f}%"
                                zadanie.touch()
                    except Exception:
                        pass
                elif linia == "progress=end":
                    break

        kod_wyjscia = proc.wait()
        if zadanie.cancel_requested.is_set():
            raise AnulowanoPrzezUzytkownika()
        if kod_wyjscia != 0 or not os.path.exists(plik_tmp):
            raise Exception(f"FFmpeg zakończył pracę z błędem (kod: {kod_wyjscia}).")

        shutil.move(plik_tmp, wyjscie)
        return wyjscie
    except AnulowanoPrzezUzytkownika:
        try:
            proc.kill()
        except Exception:
            pass
        raise
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass
        raise

def konwertuj_plik_ogladajanime_w_kolejce(zadanie, exe_ffmpeg, katalog_temp):
    wejscie = zadanie.local_convert_path
    if not wejscie or not os.path.exists(wejscie):
        raise Exception("Wybrany plik wideo nie istnieje na dysku.")

    katalog_doc = os.path.dirname(wejscie)
    baza_nazwy = os.path.splitext(os.path.basename(wejscie))[0]
    wyjscie = zbuduj_sciezke_konwert(katalog_doc, baza_nazwy)

    with lock:
        zadanie.title = os.path.basename(wyjscie)
        zadanie.touch()

    konwertuj_wideo_ogladajanime(
        exe_ffmpeg,
        wejscie,
        wyjscie,
        zadanie,
        katalog_temp,
        status_label="Konwersja kolorów (ogladajanime mode)..."
    )

    with lock:
        zadanie.output_path = wyjscie
        zadanie.progress = 1.0
        zadanie.touch()

def proces_pobierania(zadanie):
    global aktywne_pobierania, aktywne_wypalania, _ostatni_koniec_zadania_mono
    org_url = zadanie.url
    format_wideo = zadanie.format
    docelowa_wysokosc = zadanie.target_height
    wybrana_jakosc = zadanie.selected_quality
    katalog = zadanie.katalog
    typ_pobierania = zadanie.typ
    is_retro = zadanie.retro_mode
    is_burn = bool(zadanie.retro_mode and zadanie.burn_subs)
    is_ogladajanime = bool(zadanie.ogladajanime)
    is_keep_original = bool(is_ogladajanime and zadanie.keep_original)
    should_invert = bool(is_ogladajanime)
    sub_mode = zadanie.sub_mode
    sub_langs = list(zadanie.sub_langs)
    custom_name_enabled = zadanie.custom_name_enabled
    assigned_number = zadanie.assigned_number
    assigned_filename = zadanie.assigned_filename

    os.makedirs(katalog, exist_ok=True)
    katalog_temp = pobierz_katalog_temp_zadania(zadanie.id)

    exe_ffmpeg, ffmpeg_dir = znajdz_ffmpeg()

    if assigned_filename:
        szablon_wyjsciowy = f"{assigned_filename.replace('%', '%%')}.%(ext)s"
    else:
        szablon_wyjsciowy = '%(title)s.%(ext)s'

    jest_vk = jest_vk_url(org_url)
    aktualny_url = normalizuj_url_vk(org_url) if jest_vk else org_url
    special_sub_url = None
    special_temp_video = None
    special_temp_sub = None
    special_final_video = None
    sub_ext = 'vtt'
    pobieranie_zakonczone_sukcesem = False
    wstrzymano_zadanie = False
    pominieto_zadanie = False
    rozwinieto_playliste = False
    ostatni_plik_wyjsciowy = None
    ostatni_tick_progresu = 0.0
    wyznaczona_baza_docelowa = assigned_filename
    zastap_konflikt = False
    konflikt_sprawdzony = False

    is_heavy_task = bool(is_burn or should_invert)
    slot_ctx = {"ma_slot": True, "zarejestrowane": []}

    def _release_slot():
        global aktywne_pobierania, aktywne_wypalania
        with lock:
            if slot_ctx["ma_slot"]:
                aktywne_pobierania = max(0, aktywne_pobierania - 1)
                if is_heavy_task:
                    aktywne_wypalania = max(0, aktywne_wypalania - 1)
                slot_ctx["ma_slot"] = False

    def _reacquire_slot():
        global aktywne_pobierania, aktywne_wypalania
        while True:
            if zadanie.cancel_requested.is_set():
                raise AnulowanoPrzezUzytkownika()
            if zadanie.pause_requested.is_set():
                raise WstrzymanoPrzezUzytkownika()
            with lock:
                if slot_ctx["ma_slot"]:
                    return
                try:
                    lim = int(ui_state.get("limit", "3"))
                except (ValueError, TypeError):
                    lim = 1
                if is_heavy_task or aktywne_wypalania > 0:
                    lim = 1
                if aktywne_pobierania < lim:
                    aktywne_pobierania += 1
                    if is_heavy_task:
                        aktywne_wypalania += 1
                    slot_ctx["ma_slot"] = True
                    return
                if zadanie.status != "queued" or "Oczekiwanie na wolny slot" not in zadanie.status_text:
                    zadanie.status = "queued"
                    zadanie.status_text = "Oczekiwanie na wolny slot..."
                    zadanie.touch()
            time.sleep(0.15)

    slot_ctx["release"] = _release_slot
    slot_ctx["reacquire"] = _reacquire_slot

    try:
        if zadanie.cancel_requested.is_set():
            raise AnulowanoPrzezUzytkownika()
        if zadanie.pause_requested.is_set():
            raise WstrzymanoPrzezUzytkownika()

        if zadanie.local_convert_path:
            konwertuj_plik_ogladajanime_w_kolejce(zadanie, exe_ffmpeg, katalog_temp)
            pobieranie_zakonczone_sukcesem = True
            return

        jest_mega = bool(re.search(r'mega\.(?:co\.)?nz/', org_url, re.IGNORECASE))
        jest_okru = bool(re.search(r'(?:ok\.ru|odnoklassniki\.ru)/', org_url, re.IGNORECASE))
        jest_domena_retro = is_retro and DOMAIN_TARGET in org_url

        if zadanie.playlist_url and not jest_mega and not jest_okru and not jest_vk and not jest_domena_retro:
            with lock:
                zadanie.status = "checking"
                zadanie.status_text = "Pobieranie listy odcinków z playlisty..."
                zadanie.touch()

            opts_pl = bazowe_opcje_ytdlp(zadanie.playlist_url)
            opts_pl['extract_flat'] = 'in_playlist'
            opts_pl['noplaylist'] = False
            opts_pl['playlistend'] = 300
            with yt_dlp.YoutubeDL(opts_pl) as ydl_pl:
                info_pl = ydl_pl.extract_info(zadanie.playlist_url, download=False)

            if info_pl and info_pl.get('entries'):
                wpisy = [
                    e for e in info_pl['entries']
                    if isinstance(e, dict) and (e.get('id') or e.get('url') or e.get('webpage_url'))
                ]
                if len(wpisy) > 1:
                    tytul_pl = info_pl.get('title') or "Playlista"
                    wybrane, czy_podfolder = zapytaj_o_odcinki_playlisty(tytul_pl, wpisy, zadanie=zadanie)
                    if not wybrane:
                        raise AnulowanoPrzezUzytkownika()

                    if assigned_number is not None:
                        zwolnij_numer_licznika(assigned_number)
                        assigned_number = None
                        zadanie.assigned_number = None

                    katalog_pl = katalog
                    if czy_podfolder:
                        bezpieczny_folder = re.sub(r'[\\/*?:"<>|]', "", tytul_pl).strip() or "Playlista"
                        katalog_pl = os.path.join(katalog, bezpieczny_folder)
                        os.makedirs(katalog_pl, exist_ok=True)

                    baza_czasu = time.time_ns()
                    with lock:
                        szablon_akt = zadanie.szablon_nazwy or ui_state.get("szablon_nazwy", "film nr %N%")
                        akt_szer = licznik_szerokosc
                    ma_n = custom_name_enabled and ("%N%" in szablon_akt)
                    for idx_ep, ep in enumerate(wybrane):
                        ep_url = ep.get('webpage_url') or ep.get('url')
                        if ep_url and not ep_url.startswith('http') and ep.get('id'):
                            ep_url = f"https://www.youtube.com/watch?v={ep['id']}"
                        elif not ep_url and ep.get('id'):
                            ep_url = f"https://www.youtube.com/watch?v={ep['id']}"
                        if not ep_url:
                            continue

                        ep_num = None
                        ep_name = None
                        if custom_name_enabled:
                            if ma_n:
                                ep_num = zarezerwuj_kolejny_numer()
                                ep_name = zbuduj_bezpieczna_nazwe_pliku(szablon_akt, ep_num, 0, akt_szer)
                            else:
                                ep_name = zbuduj_bezpieczna_nazwe_pliku(szablon_akt, None, idx_ep)

                        nowe_zad = ZadaniePobierania(
                            zadanie_id=f"{baza_czasu}_pl_{idx_ep}",
                            url=ep_url,
                            format_wideo=format_wideo,
                            target_height=docelowa_wysokosc,
                            selected_quality=wybrana_jakosc,
                            katalog=katalog_pl,
                            typ=typ_pobierania,
                            retro_mode=is_retro,
                            burn_subs=is_burn,
                            ogladajanime=is_ogladajanime,
                            sub_mode=sub_mode,
                            sub_langs=sub_langs,
                            custom_name_enabled=custom_name_enabled,
                            assigned_number=ep_num,
                            assigned_filename=ep_name,
                            initial_title=ep.get('title'),
                            playlist_url=None,
                            keep_original=is_keep_original,
                            szablon_nazwy=szablon_akt
                        )
                        zarejestruj_i_kolejkuj_zadanie(nowe_zad)

                    okno.after(0, odswiez_podglad_licznika)
                    zapisz_ustawienia()
                    rozwinieto_playliste = True
                    return

        if jest_mega:
            pobierz_z_mega(zadanie, exe_ffmpeg, katalog_temp, slot_ctx=slot_ctx)
            pobieranie_zakonczone_sukcesem = True
            return

        sciezki_ytdlp = {
            'home': katalog,
            'temp': katalog_temp
        }

        if jest_domena_retro:
            if not HAS_SELENIUM:
                raise Exception("Brakuje biblioteki Selenium! Wpisz w konsoli: pip install selenium")

            with lock:
                zadanie.status = "checking"
                zadanie.status_text = "Ładowanie strony..."
                zadanie.touch()

            if not _selenium_semaphore.acquire(timeout=25):
                raise Exception("Przekroczono czas oczekiwania na przeglądarkę.")

            driver = None
            service = None
            try:
                driver, service = _utworz_chrome_z_logami_sieci(headless=True)
                driver.get(org_url)

                timeout = 15
                start_time = time.time()
                js_video_url = None
                js_sub_url = None

                while time.time() - start_time < timeout:
                    if zadanie.cancel_requested.is_set():
                        raise AnulowanoPrzezUzytkownika()
                    if zadanie.pause_requested.is_set():
                        raise WstrzymanoPrzezUzytkownika()

                    html_src = driver.page_source
                    if not js_video_url:
                        v_match = re.search(r'VIDEO_SOURCES\s*=\s*\[(.*?)\]', html_src, re.DOTALL)
                        if v_match:
                            srcs = re.findall(r'''src\s*:\s*['"]([^'"]+)['"]''', v_match.group(1))
                            if srcs:
                                js_video_url = srcs[0]

                    if not js_sub_url:
                        s_match = re.search(r'SUBTITLE_TRACKS\s*=\s*\[(.*?)\]', html_src, re.DOTALL)
                        if s_match:
                            for block in s_match.group(1).split('{'):
                                if re.search(r"['\"]pl['\"]|['\"]Polski['\"]|['\"]pl-PL['\"]", block, re.IGNORECASE):
                                    src_m = re.search(r'''src\s*:\s*['"]([^'"]+)['"]''', block)
                                    if src_m:
                                        js_sub_url = src_m.group(1)

                    if not js_sub_url:
                        sub_links = re.findall(r'["\']([^"\']+\.(?:vtt|srt|ass)(?:[?#][^"\']*)?)["\']', html_src, re.IGNORECASE)
                        if sub_links:
                            for link in sub_links:
                                if 'pl' in link.lower() or 'polski' in link.lower():
                                    js_sub_url = link
                                    break
                            if not js_sub_url:
                                js_sub_url = sub_links[0]

                    if js_video_url and js_sub_url:
                        break
                    elif js_video_url and (time.time() - start_time > 8):
                        break
                    time.sleep(0.8)

                if assigned_filename:
                    vid_title = assigned_filename
                else:
                    vid_title = driver.title.replace(PREFIX_TARGET, "").strip()
                    vid_title = re.sub(r'[\\/*?:"<>|%,\'=]', "", vid_title).strip() or FALLBACK_TITLE
            finally:
                _zamknij_chrome_bezpiecznie(driver, service)
                _selenium_semaphore.release()

            if not js_video_url:
                raise Exception("Przekroczono limit czasu. Źródło strumienia nie pojawiło się w kodzie strony.")

            with lock:
                zadanie.title = vid_title
                zadanie.touch()

            aktualny_url = urljoin(org_url, js_video_url)
            if js_sub_url:
                special_sub_url = urljoin(org_url, js_sub_url)

            if special_sub_url:
                parsed_sub = special_sub_url.lower()
                if '.ass' in parsed_sub: sub_ext = 'ass'
                elif '.srt' in parsed_sub: sub_ext = 'srt'
                else: sub_ext = 'vtt'

                temp_timestamp = f"{int(time.time() * 1000)}_{zadanie.id.split('_')[-1]}"
                special_temp_video = os.path.join(katalog_temp, f"vid_{temp_timestamp}.mp4")
                special_temp_sub = os.path.join(katalog_temp, f"sub_{temp_timestamp}.{sub_ext}")
                special_final_video = os.path.join(katalog, f"{vid_title}.mp4" if is_burn else f"{vid_title}.mkv")
                sciezki_ytdlp = {'home': katalog_temp, 'temp': katalog_temp}
                szablon_wyjsciowy = os.path.basename(special_temp_video)
                wyznaczona_baza_docelowa = vid_title
            else:
                szablon_wyjsciowy = f"{vid_title.replace('%', '%%')}.mp4"
                wyznaczona_baza_docelowa = vid_title

        def progress_hook(d):
            nonlocal ostatni_plik_wyjsciowy, ostatni_tick_progresu
            if zadanie.cancel_requested.is_set():
                raise AnulowanoPrzezUzytkownika()
            if zadanie.pause_requested.is_set():
                raise WstrzymanoPrzezUzytkownika()

            if d['status'] == 'downloading':
                teraz = time.time()
                if teraz - ostatni_tick_progresu < 0.20:
                    return
                ostatni_tick_progresu = teraz

                total_bytes = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
                downloaded = d.get('downloaded_bytes') or 0
                if total_bytes > 0:
                    prog = min(1.0, downloaded / total_bytes)
                else:
                    p_raw = re.sub(r'[^0-9.]', '', d.get('_percent_str', '0'))
                    prog = min(1.0, float(p_raw) / 100.0) if p_raw else 0.0

                p_str = d.get('_percent_str', f'{prog * 100:.1f}%').strip()
                speed = d.get('_speed_str', '---').strip()
                eta = d.get('_eta_str', '---').strip()

                nowy_tytul = None
                fn = d.get('filename')
                if fn:
                    ostatni_plik_wyjsciowy = fn
                    if not assigned_filename:
                        baza = os.path.splitext(os.path.basename(fn))[0]
                        baza = re.sub(r'\.f\d+$', '', baza)
                        if baza:
                            nowy_tytul = baza

                with lock:
                    if nowy_tytul:
                        zadanie.title = nowy_tytul
                    zadanie.status = "downloading"
                    zadanie.progress = prog
                    zadanie.status_text = f"{p_str} • {speed} • Pozostało: {eta}"
                    zadanie.touch()

            elif d['status'] == 'finished':
                fn = d.get('filename')
                if fn:
                    ostatni_plik_wyjsciowy = fn
                with lock:
                    zadanie.status = "processing"
                    zadanie.progress = 1.0
                    zadanie.status_text = "Scalanie i przenoszenie z folderu temp..."
                    zadanie.touch()

        def postprocessor_hook(d):
            nonlocal ostatni_plik_wyjsciowy
            if d.get('status') == 'finished':
                info_dict = d.get('info_dict') or {}
                fp = info_dict.get('filepath')
                if fp:
                    ostatni_plik_wyjsciowy = fp

        ydl_logger = YtdlpLogger()
        ydl_opts = bazowe_opcje_ytdlp(aktualny_url)
        ydl_opts.update({
            'format': format_wideo if not jest_domena_retro else 'best',
            'paths': sciezki_ytdlp,
            'outtmpl': szablon_wyjsciowy,
            'noplaylist': True,
            'continuedl': True,
            'overwrites': bool(assigned_filename),
            'retries': 5,
            'fragment_retries': 5,
            'concurrent_fragment_downloads': 16,
            'buffersize': 1024 * 1024,
            'http_chunk_size': 10 * 1024 * 1024,
            'progress_hooks': [progress_hook],
            'postprocessor_hooks': [postprocessor_hook],
            'logger': ydl_logger
        })
        if ffmpeg_dir:
            ydl_opts['ffmpeg_location'] = ffmpeg_dir

        if jest_domena_retro:
            ydl_opts['http_headers'] = {
                'Referer': org_url,
                'User-Agent': DEFAULT_USER_AGENT
            }
        else:
            postprocessors = []
            if "Tylko Audio" in typ_pobierania:
                postprocessors.append({'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'})
            else:
                ydl_opts['merge_output_format'] = 'mp4'
                ydl_opts['format_sort'] = ['res', 'fps', 'ext:mp4:m4a', 'vcodec:h264']
            if postprocessors:
                ydl_opts['postprocessors'] = postprocessors

        def zastosuj_wybor_uzytkownika(kontynuowac, wlasna_nazwa_wlaczona, nowa_nazwa_uzytkownika, licz_do_licznika_lokalnie, domyslny_tytul):
            nonlocal assigned_filename, assigned_number, custom_name_enabled, szablon_wyjsciowy
            if not kontynuowac:
                raise AnulowanoPrzezUzytkownika()

            licznik_zmieniony_lokalnie = False
            custom_name_enabled = bool(wlasna_nazwa_wlaczona)
            with lock:
                zadanie.custom_name_enabled = custom_name_enabled

            if not custom_name_enabled:
                if assigned_number is not None:
                    if zwolnij_numer_licznika(assigned_number):
                        licznik_zmieniony_lokalnie = True
                    assigned_number = None
                    with lock:
                        zadanie.assigned_number = None
                assigned_filename = None
                with lock:
                    zadanie.assigned_filename = None
                    if domyslny_tytul:
                        zadanie.title = domyslny_tytul
                szablon_wyjsciowy = '%(title)s.%(ext)s'
                ydl_opts['outtmpl'] = szablon_wyjsciowy
                ydl_opts['overwrites'] = False
            else:
                if not licz_do_licznika_lokalnie and assigned_number is not None:
                    if zwolnij_numer_licznika(assigned_number):
                        licznik_zmieniony_lokalnie = True
                    assigned_number = None
                    with lock:
                        zadanie.assigned_number = None
                elif licz_do_licznika_lokalnie and assigned_number is None:
                    assigned_number = zarezerwuj_kolejny_numer()
                    with lock:
                        zadanie.assigned_number = assigned_number
                    licznik_zmieniony_lokalnie = True

                with lock:
                    surowa_domyslna = zadanie.szablon_nazwy or ui_state.get("szablon_nazwy", "film nr %N%")
                    akt_szer = licznik_szerokosc
                surowa = nowa_nazwa_uzytkownika or surowa_domyslna
                if "%N%" in surowa:
                    if licz_do_licznika_lokalnie and assigned_number is not None:
                        surowa = surowa.replace("%N%", formatuj_numer_licznika(assigned_number, akt_szer))
                    else:
                        surowa = surowa.replace("%N%", "").strip()
                oczyszczona = re.sub(r'[\\/*?:"<>|]', "", surowa).strip()
                if oczyszczona:
                    assigned_filename = oczyszczona
                    with lock:
                        zadanie.assigned_filename = oczyszczona
                        zadanie.title = oczyszczona
                    szablon_wyjsciowy = f"{assigned_filename}.%(ext)s"
                    ydl_opts['outtmpl'] = szablon_wyjsciowy
                    ydl_opts['overwrites'] = True

            if licznik_zmieniony_lokalnie:
                okno.after(0, odswiez_podglad_licznika)
                zapisz_ustawienia()

        def przygotuj_fallback_z_metadanych(meta_dict, domyslny_referer, wybrana_wys):
            nonlocal aktualny_url, szablon_wyjsciowy, wyznaczona_baza_docelowa
            strumienie = dict(meta_dict.get("streams_by_height") or {})
            tytul_fb = meta_dict.get("title") or "Video"
            referer_fb = meta_dict.get("referer") or domyslny_referer
            docelowa_wys_fb = wybrana_wys
            uzyj_hls_url = False
            hls_info = None

            if not assigned_filename:
                with lock:
                    zadanie.title = tytul_fb

            if (
                "Tylko Audio" not in typ_pobierania
                and docelowa_wys_fb is not None
                and docelowa_wys_fb not in strumienie
                and meta_dict.get("hls_url")
            ):
                try:
                    hls_info = pobierz_z_cache_lub_ytdlp(meta_dict["hls_url"], allow_vk=True)
                    hls_wys = wyciagnij_dostepne_wysokosci(hls_info)
                    if hls_wys and (docelowa_wys_fb in hls_wys or not strumienie or max(hls_wys) > max(strumienie.keys())):
                        uzyj_hls_url = True
                except Exception:
                    hls_info = None

            if "Tylko Audio" not in typ_pobierania and docelowa_wys_fb is not None and not uzyj_hls_url and strumienie:
                if docelowa_wys_fb not in strumienie:
                    alternatywa = wybierz_alternatywna_wysokosc(strumienie.keys(), docelowa_wys_fb)
                    with lock:
                        zadanie.status = "checking"
                        zadanie.status_text = f"Oczekuje na wybór jakości (brak {wybrana_jakosc})..."
                        zadanie.touch()

                    kontynuowac, wlasna_wl, nowa_nazwa_uzytkownika, licz_lokalnie = zapytaj_o_rozdzielczosc_i_nazwe(
                        org_url=org_url,
                        tytul_filmu=tytul_fb,
                        wybrana_res_str=wybrana_jakosc,
                        dostepne_wysokosci=set(strumienie.keys()),
                        alternatywna_wysokosc=alternatywa,
                        custom_name_enabled=custom_name_enabled,
                        domyslnie_licz_do_licznika=(assigned_number is not None),
                        aktualna_nazwa=assigned_filename,
                        zadanie=zadanie
                    )
                    zastosuj_wybor_uzytkownika(kontynuowac, wlasna_wl, nowa_nazwa_uzytkownika, licz_lokalnie, tytul_fb)
                    docelowa_wys_fb = alternatywa

            if not assigned_filename:
                wyznaczona_baza_docelowa = tytul_fb
                szablon_wyjsciowy = f"{tytul_fb.replace('%', '%%')}.%(ext)s"
                ydl_opts['outtmpl'] = szablon_wyjsciowy
            else:
                wyznaczona_baza_docelowa = assigned_filename

            if uzyj_hls_url and meta_dict.get("hls_url"):
                aktualny_url = meta_dict["hls_url"]
                ydl_opts['format'] = wybierz_optymalny_format_dla_info(hls_info, typ_pobierania, docelowa_wys_fb)
            elif strumienie:
                if docelowa_wys_fb and docelowa_wys_fb in strumienie:
                    aktualny_url = strumienie[docelowa_wys_fb]
                elif docelowa_wys_fb:
                    dost = sorted(strumienie.keys(), reverse=True)
                    niz = [h for h in dost if h <= docelowa_wys_fb]
                    wyb = max(niz) if niz else min(dost)
                    aktualny_url = strumienie[wyb]
                else:
                    aktualny_url = strumienie[max(strumienie.keys())]
                ydl_opts['format'] = 'best'
            elif meta_dict.get("hls_url"):
                aktualny_url = meta_dict["hls_url"]
                ydl_opts['format'] = buduj_format_ytdlp(typ_pobierania, docelowa_wys_fb)
            elif meta_dict.get("dash_url"):
                aktualny_url = meta_dict["dash_url"]
                ydl_opts['format'] = buduj_format_ytdlp(typ_pobierania, docelowa_wys_fb)

            ydl_opts.pop('allowed_extractors', None)
            ydl_opts['http_headers'] = {
                'Referer': referer_fb,
                'User-Agent': DEFAULT_USER_AGENT
            }

        def przygotuj_fallback_okru(wybrana_wys):
            with lock:
                zadanie.status = "checking"
                zadanie.status_text = "Pobieranie informacji z OK.ru..."
                zadanie.touch()
            ok_info = pobierz_dane_okru(org_url)
            przygotuj_fallback_z_metadanych(ok_info, "https://ok.ru/", wybrana_wys)

        def przygotuj_fallback_vk(wybrana_wys):
            with lock:
                zadanie.status = "checking"
                zadanie.status_text = "Pobieranie informacji z VK Video..."
                zadanie.touch()
            vk_info = pobierz_dane_vk(org_url)
            przygotuj_fallback_z_metadanych(vk_info, "https://vkvideo.ru/", wybrana_wys)

        def przygotuj_fallback_embed(wybrana_wys):
            with lock:
                zadanie.status = "checking"
                zadanie.status_text = "Skanowanie osadzonego odtwarzacza <iframe>..."
                zadanie.touch()
            emb_info = pobierz_dane_uniwersalny_embed(org_url)
            przygotuj_fallback_z_metadanych(emb_info, org_url, wybrana_wys)

        przelaczono_na_fallback = False

        def sprawdz_i_rozwiaz_konflikt_przed_pobraniem():
            nonlocal assigned_filename, wyznaczona_baza_docelowa, szablon_wyjsciowy, special_final_video, zastap_konflikt, konflikt_sprawdzony
            if konflikt_sprawdzony or not wyznaczona_baza_docelowa:
                return
            if jest_domena_retro and special_sub_url and not is_burn:
                ext_cel = ".mkv"
            elif "Tylko Audio" in typ_pobierania:
                ext_cel = ".mp3"
            else:
                ext_cel = ".mp4"

            akcja_konf, nowa_baza, _ = zapytaj_o_konflikt_pliku(
                zadanie,
                katalog,
                wyznaczona_baza_docelowa,
                ext_cel,
                bool(is_ogladajanime and is_keep_original),
                slot_ctx
            )
            konflikt_sprawdzony = True
            zastap_konflikt = (akcja_konf == "overwrite")
            if akcja_konf == "rename":
                assigned_filename = nowa_baza
                wyznaczona_baza_docelowa = nowa_baza
                with lock:
                    zadanie.assigned_filename = nowa_baza
                    zadanie.title = nowa_baza
                    zadanie.touch()
                if jest_domena_retro:
                    if special_sub_url:
                        special_final_video = os.path.join(katalog, f"{nowa_baza}{ext_cel}")
                    else:
                        szablon_wyjsciowy = f"{nowa_baza.replace('%', '%%')}.mp4"
                        ydl_opts['outtmpl'] = szablon_wyjsciowy
                else:
                    szablon_wyjsciowy = f"{nowa_baza.replace('%', '%%')}.%(ext)s"
                    ydl_opts['outtmpl'] = szablon_wyjsciowy
            ydl_opts['overwrites'] = True

        if jest_vk:
            przygotuj_fallback_vk(docelowa_wysokosc)
            przelaczono_na_fallback = True
        elif not jest_domena_retro:
            sprawdz_info = (
                not assigned_filename
                or ("Tylko Audio" not in typ_pobierania and (docelowa_wysokosc is not None or sub_mode != "Brak"))
            )

            if sprawdz_info:
                with lock:
                    zadanie.status = "checking"
                    zadanie.status_text = "Sprawdzanie dostępnych informacji i nazwy pliku..."
                    zadanie.touch()

                try:
                    info = pobierz_z_cache_lub_ytdlp(aktualny_url)
                except (AnulowanoPrzezUzytkownika, WstrzymanoPrzezUzytkownika, PominietoPrzezUzytkownika):
                    raise
                except Exception as check_err:
                    err_str = str(check_err)
                    if jest_okru and "JSON object must be" in err_str:
                        przygotuj_fallback_okru(docelowa_wysokosc)
                        przelaczono_na_fallback = True
                        info = None
                    elif zadanie.from_iframe or "Unsupported URL" in err_str or "No video formats" in err_str:
                        try:
                            przygotuj_fallback_embed(docelowa_wysokosc)
                            przelaczono_na_fallback = True
                            info = None
                        except (AnulowanoPrzezUzytkownika, WstrzymanoPrzezUzytkownika, PominietoPrzezUzytkownika):
                            raise
                        except Exception:
                            raise check_err
                    else:
                        raise

                if not przelaczono_na_fallback and info:
                    tytul_do_okna = info.get('title') or ""
                    if tytul_do_okna and not assigned_filename:
                        with lock:
                            zadanie.title = tytul_do_okna
                            zadanie.touch()

                    wybrana_wys_finalna = docelowa_wysokosc
                    if docelowa_wysokosc is not None and "Tylko Audio" not in typ_pobierania:
                        dostepne_wysokosci = wyciagnij_dostepne_wysokosci(info)
                        if dostepne_wysokosci and docelowa_wysokosc not in dostepne_wysokosci:
                            alternatywna_wysokosc = wybierz_alternatywna_wysokosc(dostepne_wysokosci, docelowa_wysokosc)
                            with lock:
                                zadanie.status = "checking"
                                zadanie.status_text = f"Oczekuje na wybór jakości (brak {wybrana_jakosc})..."
                                zadanie.touch()

                            kontynuowac, wlasna_wl, nowa_nazwa_uzytkownika, licz_lokalnie = zapytaj_o_rozdzielczosc_i_nazwe(
                                org_url=org_url,
                                tytul_filmu=tytul_do_okna,
                                wybrana_res_str=wybrana_jakosc,
                                dostepne_wysokosci=dostepne_wysokosci,
                                alternatywna_wysokosc=alternatywna_wysokosc,
                                custom_name_enabled=custom_name_enabled,
                                domyslnie_licz_do_licznika=(assigned_number is not None),
                                aktualna_nazwa=assigned_filename,
                                zadanie=zadanie
                            )
                            zastosuj_wybor_uzytkownika(kontynuowac, wlasna_wl, nowa_nazwa_uzytkownika, licz_lokalnie, tytul_do_okna)
                            wybrana_wys_finalna = alternatywna_wysokosc

                        ydl_opts['format'] = wybierz_optymalny_format_dla_info(info, typ_pobierania, wybrana_wys_finalna)

                    if sub_mode != "Brak" and "Tylko Audio" not in typ_pobierania:
                        dostepne_sub = wyciagnij_dostepne_napisy(info)
                        if dostepne_sub:
                            if sub_mode == "Wybierz z listy...":
                                with lock:
                                    zadanie.status = "checking"
                                    zadanie.status_text = "Oczekuje na wybór języków napisów..."
                                    zadanie.touch()
                                sub_langs = zapytaj_o_jezyki_napisow(tytul_do_okna, dostepne_sub, zadanie=zadanie)
                            if sub_langs:
                                ydl_opts['writesubtitles'] = True
                                ydl_opts['writeautomaticsub'] = True
                                ydl_opts['subtitleslangs'] = sub_langs
                                ydl_opts['subtitlesformat'] = 'srt/vtt/best'
                                if not is_burn:
                                    ydl_opts.setdefault('postprocessors', []).append({
                                        'key': 'FFmpegEmbedSubtitle',
                                        'already_have_subtitle': False
                                    })

                    if not assigned_filename:
                        wyznaczona_baza_docelowa = wylicz_baze_nazwy_ytdlp(info, tytul_do_okna or "Video")
                        szablon_wyjsciowy = f"{wyznaczona_baza_docelowa.replace('%', '%%')}.%(ext)s"
                        ydl_opts['outtmpl'] = szablon_wyjsciowy
                    else:
                        wyznaczona_baza_docelowa = assigned_filename

        sprawdz_i_rozwiaz_konflikt_przed_pobraniem()

        with lock:
            zadanie.status = "downloading"
            zadanie.status_text = "Pobieranie części do folderu temp..."
            zadanie.touch()

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([aktualny_url])
        except (AnulowanoPrzezUzytkownika, WstrzymanoPrzezUzytkownika, PominietoPrzezUzytkownika):
            raise
        except Exception as dl_err:
            dl_err_str = ydl_logger.last_error() or str(dl_err)
            if jest_okru and not przelaczono_na_fallback and "JSON object must be" in dl_err_str:
                przygotuj_fallback_okru(docelowa_wysokosc)
                sprawdz_i_rozwiaz_konflikt_przed_pobraniem()
                with lock:
                    zadanie.status = "downloading"
                    zadanie.status_text = "Pobieranie z OK.ru do folderu temp..."
                    zadanie.touch()
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([aktualny_url])
            elif not przelaczono_na_fallback and (zadanie.from_iframe or "Unsupported URL" in dl_err_str or "No video formats" in dl_err_str):
                try:
                    przygotuj_fallback_embed(docelowa_wysokosc)
                    sprawdz_i_rozwiaz_konflikt_przed_pobraniem()
                    with lock:
                        zadanie.status = "downloading"
                        zadanie.status_text = "Pobieranie z <iframe> do folderu temp..."
                        zadanie.touch()
                    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                        ydl.download([aktualny_url])
                except (AnulowanoPrzezUzytkownika, WstrzymanoPrzezUzytkownika, PominietoPrzezUzytkownika):
                    raise
                except Exception:
                    raise Exception(dl_err_str)
            else:
                raise Exception(dl_err_str)

        if special_sub_url and os.path.exists(special_temp_video):
            with lock:
                zadanie.status = "processing"
                zadanie.status_text = "Pobieranie napisów do temp..."
                zadanie.touch()

            try:
                req_sub = urllib.request.Request(special_sub_url, headers={
                    'User-Agent': DEFAULT_USER_AGENT,
                    'Referer': org_url
                })
                sub_data = urllib.request.urlopen(req_sub, timeout=10).read()
                with open(special_temp_sub, 'wb') as f:
                    f.write(sub_data)

                with lock:
                    if is_burn and is_ogladajanime and not is_keep_original:
                        zadanie.status_text = "Odwracanie kolorów i wypalanie napisów..."
                    elif is_burn:
                        zadanie.status_text = "Wypalanie napisów (.mp4)..."
                    elif is_ogladajanime and not is_keep_original:
                        zadanie.status_text = "Odwracanie kolorów (ogladajanime mode)..."
                    else:
                        zadanie.status_text = "Wklejanie napisów i zapisywanie..."
                    zadanie.touch()

                c_flags = 0x08000000 if os.name == 'nt' else 0
                vid_base = os.path.basename(special_temp_video)
                sub_base = os.path.basename(special_temp_sub)
                temp_out_name = f"merged_{os.path.basename(special_final_video)}"

                inwertuj_w_kroku_napisow = is_ogladajanime and not is_keep_original
                if is_burn:
                    vf_chain = f"negate,subtitles={sub_base}" if inwertuj_w_kroku_napisow else f"subtitles={sub_base}"
                    param_v, param_a, param_kontener = buduj_parametry_enkodera_wideo(
                        exe_ffmpeg, special_temp_video, ext_wyj=os.path.splitext(temp_out_name)[1] or ".mp4"
                    )
                    cmd = [exe_ffmpeg, '-y', '-i', vid_base, '-vf', vf_chain, *param_v, *param_a, *param_kontener, temp_out_name]
                else:
                    sub_codec = 'ass' if sub_ext == 'ass' else 'srt'
                    if inwertuj_w_kroku_napisow:
                        param_v, param_a, param_kontener = buduj_parametry_enkodera_wideo(
                            exe_ffmpeg, special_temp_video, ext_wyj=os.path.splitext(temp_out_name)[1] or ".mp4"
                        )
                        cmd = [
                            exe_ffmpeg, '-y', '-i', vid_base, '-i', sub_base,
                            '-vf', 'negate', *param_v,
                            *param_a, '-c:s', sub_codec, '-metadata:s:s:0', 'language=pl', *param_kontener, temp_out_name
                        ]
                    else:
                        cmd = [
                            exe_ffmpeg, '-y', '-i', vid_base, '-i', sub_base,
                            '-c', 'copy', '-c:s', sub_codec, '-metadata:s:s:0', 'language=pl', temp_out_name
                        ]
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=c_flags, cwd=katalog_temp)
                temp_out_full = os.path.join(katalog_temp, temp_out_name)
                if os.path.exists(temp_out_full):
                    if zastap_konflikt and os.path.exists(special_final_video):
                        try:
                            os.remove(special_final_video)
                        except Exception:
                            pass
                    shutil.move(temp_out_full, special_final_video)
                elif os.path.exists(special_temp_video) and (zastap_konflikt or not os.path.exists(special_final_video)):
                    if zastap_konflikt and os.path.exists(special_final_video):
                        try:
                            os.remove(special_final_video)
                        except Exception:
                            pass
                    shutil.move(special_temp_video, special_final_video)
                ostatni_plik_wyjsciowy = special_final_video
            except Exception:
                if os.path.exists(special_temp_video) and (zastap_konflikt or not os.path.exists(special_final_video)):
                    if zastap_konflikt and os.path.exists(special_final_video):
                        try:
                            os.remove(special_final_video)
                        except Exception:
                            pass
                    shutil.move(special_temp_video, special_final_video)
                ostatni_plik_wyjsciowy = special_final_video
        elif ostatni_plik_wyjsciowy:
            norm_temp = os.path.normcase(os.path.abspath(katalog_temp))
            norm_plik = os.path.normcase(os.path.abspath(ostatni_plik_wyjsciowy))
            if norm_plik.startswith(norm_temp + os.sep):
                docelowy_w_katalogu = os.path.join(katalog, os.path.basename(ostatni_plik_wyjsciowy))
                if os.path.exists(ostatni_plik_wyjsciowy) and (zastap_konflikt or not os.path.exists(docelowy_w_katalogu)):
                    if zastap_konflikt and os.path.exists(docelowy_w_katalogu):
                        try:
                            os.remove(docelowy_w_katalogu)
                        except Exception:
                            pass
                    shutil.move(ostatni_plik_wyjsciowy, docelowy_w_katalogu)
                if os.path.exists(docelowy_w_katalogu):
                    ostatni_plik_wyjsciowy = docelowy_w_katalogu

        wypalono_z_napisami = False
        if is_burn and not jest_domena_retro and sub_langs and ostatni_plik_wyjsciowy:
            baza_bez_ext = os.path.splitext(ostatni_plik_wyjsciowy)[0]
            znalezione_srt = None
            for lang in sub_langs:
                kandydat = f"{baza_bez_ext}.{lang}.srt"
                if os.path.exists(kandydat):
                    znalezione_srt = kandydat
                    break
            if znalezione_srt and os.path.exists(f"{baza_bez_ext}.mp4"):
                inwertuj_w_burn = is_ogladajanime and not is_keep_original
                with lock:
                    zadanie.status = "processing"
                    zadanie.status_text = (
                        "Odwracanie kolorów i wypalanie napisów (.mp4)..."
                        if inwertuj_w_burn else "Wypalanie napisów w wideo (.mp4)..."
                    )
                    zadanie.touch()
                mp4_src = f"{baza_bez_ext}.mp4"
                temp_srt = os.path.join(katalog_temp, "burn_sub.srt")
                mp4_tmp = os.path.join(katalog_temp, "burn_out.mp4")
                shutil.copy2(znalezione_srt, temp_srt)
                c_flags = 0x08000000 if os.name == 'nt' else 0
                vf_chain = "negate,subtitles=burn_sub.srt" if inwertuj_w_burn else "subtitles=burn_sub.srt"
                param_v, param_a, param_kontener = buduj_parametry_enkodera_wideo(
                    exe_ffmpeg, mp4_src, ext_wyj=".mp4"
                )
                cmd = [
                    exe_ffmpeg, '-y', '-i', mp4_src,
                    '-vf', vf_chain,
                    *param_v, *param_a, *param_kontener, mp4_tmp
                ]
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=c_flags, cwd=katalog_temp)
                if os.path.exists(mp4_tmp):
                    shutil.move(mp4_tmp, mp4_src)
                    if inwertuj_w_burn:
                        wypalono_z_napisami = True

        powinien_inwertowac_po = (
            should_invert
            and not wypalono_z_napisami
            and (not special_sub_url or is_keep_original)
            and "Tylko Audio" not in typ_pobierania
            and ostatni_plik_wyjsciowy
            and os.path.exists(ostatni_plik_wyjsciowy)
        )
        if powinien_inwertowac_po:
            if is_keep_original:
                katalog_doc = os.path.dirname(ostatni_plik_wyjsciowy)
                baza_konw = os.path.splitext(os.path.basename(ostatni_plik_wyjsciowy))[0]
                wyjscie_konw = zbuduj_sciezke_konwert(katalog_doc, baza_konw, zastap=zastap_konflikt)
                konwertuj_wideo_ogladajanime(
                    exe_ffmpeg,
                    ostatni_plik_wyjsciowy,
                    wyjscie_konw,
                    zadanie,
                    katalog_temp,
                    status_label="Odwracanie kolorów (+ oryginał)..."
                )
                with lock:
                    zadanie.output_path = wyjscie_konw
                    zadanie.touch()
            else:
                konwertuj_wideo_ogladajanime(
                    exe_ffmpeg,
                    ostatni_plik_wyjsciowy,
                    ostatni_plik_wyjsciowy,
                    zadanie,
                    katalog_temp,
                    status_label="Odwracanie kolorów (ogladajanime mode)..."
                )
                with lock:
                    zadanie.output_path = ostatni_plik_wyjsciowy
                    zadanie.touch()

        pobieranie_zakonczone_sukcesem = True

    except WstrzymanoPrzezUzytkownika:
        wstrzymano_zadanie = True
    except PominietoPrzezUzytkownika:
        pominieto_zadanie = True
    except AnulowanoPrzezUzytkownika:
        pobieranie_zakonczone_sukcesem = False
    except Exception as e:
        pobieranie_zakonczone_sukcesem = False
        with lock:
            zadanie.status = "error"
            zadanie.status_text = f"Błąd: {str(e)[:105]}"
            zadanie.touch()
    finally:
        licznik_zmieniony = False
        czysc_temp_po_zamku = False
        usun_karte_po_zamku = False

        with lock:
            for norm_p in slot_ctx["zarejestrowane"]:
                _aktywne_docelowe_sciezki.discard(norm_p)
            if slot_ctx["ma_slot"]:
                aktywne_pobierania = max(0, aktywne_pobierania - 1)
                if is_heavy_task:
                    aktywne_wypalania = max(0, aktywne_wypalania - 1)
                slot_ctx["ma_slot"] = False
            if not rozwinieto_playliste and not zadanie.local_convert_path and not pominieto_zadanie:
                _ostatni_koniec_zadania_mono = time.monotonic()

            if rozwinieto_playliste:
                wszystkie_zadania.pop(zadanie.id, None)
                if zadanie.id in kolejnosc_zadan:
                    kolejnosc_zadan.remove(zadanie.id)
                if assigned_number is not None:
                    licznik_zmieniony = zwolnij_numer_licznika(assigned_number)
                czysc_temp_po_zamku = True
                usun_karte_po_zamku = True
            elif wstrzymano_zadanie:
                zadanie.status = "paused"
                zadanie.status_text = "Wstrzymano (części zachowane w temp)"
                zadanie.touch()
            elif pominieto_zadanie:
                zadanie.status = "skipped"
                zadanie.status_text = "Pominięto (plik już istnieje w folderze)"
                zadanie.touch()
                czysc_temp_po_zamku = True
                if assigned_number is not None:
                    licznik_zmieniony = zwolnij_numer_licznika(assigned_number)
                    zadanie.assigned_number = None
            elif pobieranie_zakonczone_sukcesem:
                zadanie.status = "completed"
                zadanie.progress = 1.0
                zadanie.status_text = "Konwersja zakończona pomyślnie" if zadanie.local_convert_path else "Pobieranie zakończone pomyślnie"
                if ostatni_plik_wyjsciowy and not zadanie.output_path:
                    zadanie.output_path = ostatni_plik_wyjsciowy
                zadanie.touch()
                czysc_temp_po_zamku = True
                if assigned_number is not None:
                    zatwierdz_numer_licznika(assigned_number)
            else:
                if zadanie.status != "error":
                    zadanie.status = "cancelled"
                    zadanie.status_text = "Anulowano"
                    zadanie.touch()
                    czysc_temp_po_zamku = True
                if assigned_number is not None:
                    licznik_zmieniony = zwolnij_numer_licznika(assigned_number)
                    zadanie.assigned_number = None

        if czysc_temp_po_zamku:
            wyczysc_katalog_temp_zadania(zadanie.id)
        if usun_karte_po_zamku:
            try:
                okno.after(0, lambda zid=zadanie.id: usun_karte_ui_bez_blokady(zid))
            except Exception:
                pass
        if licznik_zmieniony:
            try:
                okno.after(0, odswiez_podglad_licznika)
            except Exception:
                pass
            zapisz_ustawienia()

def usun_karte_ui_bez_blokady(zadanie_id):
    karta = karty_zadan_ui.pop(zadanie_id, None)
    if karta:
        try:
            karta["frame"].destroy()
        except Exception:
            pass

def akcja_wstrzymaj_wznow(zadanie_id):
    global w_kolejce
    with lock:
        zad = wszystkie_zadania.get(zadanie_id)
        if not zad:
            return
        if zad.status in ("queued", "checking", "downloading", "waiting"):
            zad.pause_requested.set()
            if zad.status == "queued":
                zad.status = "paused"
                zad.status_text = "Wstrzymano"
            else:
                zad.status_text = "Wstrzymywanie..."
            zad.touch()
        elif zad.status == "paused":
            zad.pause_requested.clear()
            zad.cancel_requested.clear()
            zad.status = "queued"
            zad.status_text = "Oczekuje na wznowienie..."
            zad.touch()
            w_kolejce += 1
            kolejka_zadan.put(zad)

def akcja_anuluj_zadanie(zadanie_id):
    czysc_temp = False
    odswiez_licznik = False
    with lock:
        zad = wszystkie_zadania.get(zadanie_id)
        if not zad:
            return
        if zad.status in ("completed", "cancelled", "skipped", "error"):
            return
        zad.cancel_requested.set()
        if zad.status == "paused":
            zad.status = "cancelled"
            zad.status_text = "Anulowano"
            zad.touch()
            czysc_temp = True
            if zad.assigned_number is not None:
                if zwolnij_numer_licznika(zad.assigned_number):
                    odswiez_licznik = True
                zad.assigned_number = None
        else:
            zad.status_text = "Anulowanie..."
            zad.touch()

    if czysc_temp:
        wyczysc_katalog_temp_zadania(zadanie_id)
    if odswiez_licznik:
        okno.after(0, odswiez_podglad_licznika)
        zapisz_ustawienia()

def akcja_ponow_zadanie(zadanie_id):
    global w_kolejce
    odswiez_licznik = False
    with lock:
        zad = wszystkie_zadania.get(zadanie_id)
        if not zad or zad.status not in ("error", "cancelled", "skipped"):
            return
        zad.cancel_requested.clear()
        zad.pause_requested.clear()
        zad.progress = 0.0
        zad.output_path = None
        zad.status = "queued"
        zad.status_text = "Oczekuje w kolejce (ponowiono)..."
        szablon_akt = zad.szablon_nazwy or ui_state.get("szablon_nazwy", "film nr %N%")
        if zad.custom_name_enabled and "%N%" in szablon_akt and zad.assigned_number is None:
            akt_szer = licznik_szerokosc
            zad.assigned_number = zarezerwuj_kolejny_numer()
            zad.assigned_filename = zbuduj_bezpieczna_nazwe_pliku(szablon_akt, zad.assigned_number, 0, akt_szer)
            zad.title = zad.assigned_filename
            odswiez_licznik = True
        zad.touch()
        w_kolejce += 1
        kolejka_zadan.put(zad)

    if odswiez_licznik:
        okno.after(0, odswiez_podglad_licznika)
        zapisz_ustawienia()

def ponow_wszystkie_bledne():
    do_ponowienia = []
    with lock:
        for z_id in list(kolejnosc_zadan):
            zad = wszystkie_zadania.get(z_id)
            if zad and zad.status in ("error", "cancelled"):
                do_ponowienia.append(z_id)
    for z_id in do_ponowienia:
        akcja_ponow_zadanie(z_id)

def akcja_usun_zadanie(zadanie_id):
    with lock:
        zad = wszystkie_zadania.get(zadanie_id)
        if not zad or zad.status in ("checking", "downloading", "processing", "waiting"):
            return
        if zad.status == "queued":
            zad.cancel_requested.set()
        wszystkie_zadania.pop(zadanie_id, None)
        if zadanie_id in kolejnosc_zadan:
            kolejnosc_zadan.remove(zadanie_id)
    wyczysc_katalog_temp_zadania(zadanie_id)
    usun_karte_ui_bez_blokady(zadanie_id)

def wyczysc_zakonczone_zadania():
    do_usuniecia = []
    with lock:
        for z_id in list(kolejnosc_zadan):
            zad = wszystkie_zadania.get(z_id)
            if zad and zad.status in ("completed", "cancelled", "skipped", "error"):
                do_usuniecia.append(z_id)
    for z_id in do_usuniecia:
        akcja_usun_zadanie(z_id)

def wyczysc_podglad_linku():
    global ostatni_podglad_url, _podglad_gen
    _podglad_gen += 1
    ostatni_podglad_url = ""
    lbl_podglad_miniatura.configure(image=None, text="Brak\nminiatury")
    lbl_podglad_miniatura.image = None
    lbl_podglad_tytul.configure(text="Wklej link lub kod <iframe> powyżej, aby zobaczyć tytuł, miniaturę i dostępne jakości.")
    lbl_podglad_szczegoly.configure(text="")
    for w in ramka_chipow_jakosci.winfo_children():
        w.destroy()

def zaplanuj_podglad_linku(event=None, normalizuj=False):
    global podglad_timer_id
    if normalizuj:
        normalizuj_pole_linkow_jesli_iframe()
    if podglad_timer_id is not None:
        try:
            okno.after_cancel(podglad_timer_id)
        except Exception:
            pass
    podglad_timer_id = okno.after(420, uruchom_podglad_linku)

def _timeout_podgladu(oczekiwane_gen, url):
    if oczekiwane_gen != _podglad_gen or ostatni_podglad_url != url:
        return
    lbl_podglad_tytul.configure(text="Gotowy do dodania do kolejki")
    lbl_podglad_szczegoly.configure(text=url[:75])

def uruchom_podglad_linku():
    global ostatni_podglad_url, _podglad_gen, podglad_timer_id
    podglad_timer_id = None
    normalizuj_pole_linkow_jesli_iframe()
    tekst = pole_linkow.get("1.0", "end").strip()
    urls = parsuj_liste_linkow(tekst)
    cel_url = urls[-1] if urls else ""
    if not cel_url or not re.match(r'^https?://', cel_url, re.IGNORECASE):
        if not cel_url:
            wyczysc_podglad_linku()
        return
    if cel_url == ostatni_podglad_url:
        return

    _podglad_gen += 1
    my_gen = _podglad_gen
    ostatni_podglad_url = cel_url
    lbl_podglad_miniatura.configure(image=None, text="...")
    lbl_podglad_miniatura.image = None
    lbl_podglad_tytul.configure(text="Pobieranie podglądu linku...")
    lbl_podglad_szczegoly.configure(text=cel_url[:75])
    for w in ramka_chipow_jakosci.winfo_children():
        w.destroy()

    okno.after(15000, lambda g=my_gen, u=cel_url: _timeout_podgladu(g, u))
    threading.Thread(target=pobierz_podglad_w_tle, args=(cel_url, my_gen), daemon=True).start()

def wybierz_jakosc_z_podgladu(wysokosc):
    etykieta = f"{wysokosc}p"
    if etykieta in opcje_jakosci:
        combo_jakosc.set(etykieta)
        zapisz_ustawienia()

def pobierz_podglad_w_tle(url, my_gen):
    try:
        if my_gen != _podglad_gen:
            return
        tytul = ""
        opis_meta = ""
        thumb_url = None
        wysokosci = set()
        napisy_info = {}
        pl_url = wyciagnij_url_playlisty(url)

        if re.search(r'mega\.(?:co\.)?nz/', url, re.IGNORECASE):
            meta = pobierz_metadane_mega(url)
            tytul = meta["orig_name"]
            rozmiar_mb = meta["file_size"] / (1024 * 1024)
            opis_meta = f"Mega.nz • Rozmiar: {rozmiar_mb:.1f} MB"
        elif re.search(r'(?:ok\.ru|odnoklassniki\.ru)/', url, re.IGNORECASE):
            ok_data = pobierz_dane_okru(url)
            tytul = ok_data["title"]
            thumb_url = ok_data.get("thumbnail")
            wysokosci = set(ok_data.get("streams_by_height", {}).keys())
            czas = formatuj_czas_trwania(ok_data.get("duration"))
            opis_meta = "OK.ru" + (f" • Czas: {czas}" if czas else "")
        elif jest_vk_url(url):
            vk_data = pobierz_dane_vk(url, allow_selenium=False)
            tytul = vk_data["title"]
            thumb_url = vk_data.get("thumbnail")
            wysokosci = set(vk_data.get("streams_by_height", {}).keys())
            czas = formatuj_czas_trwania(vk_data.get("duration"))
            opis_meta = "VK Video" + (f" • Czas: {czas}" if czas else "")
        elif pl_url:
            opts = bazowe_opcje_ytdlp(pl_url)
            opts['extract_flat'] = 'in_playlist'
            opts['noplaylist'] = False
            opts['playlistend'] = 25
            opts['socket_timeout'] = 8
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(pl_url, download=False)
            if info and info.get('entries'):
                wpisy = [e for e in info['entries'] if isinstance(e, dict)]
                tytul = info.get('title') or "Playlista"
                opis_meta = f"Playlista • Liczba odcinków: {len(wpisy)}"
                if wpisy and wpisy[0].get('thumbnails'):
                    thumb_url = wpisy[0]['thumbnails'][-1].get('url')
        else:
            try:
                info = pobierz_z_cache_lub_ytdlp(url, opts_extra={'socket_timeout': 8})
            except Exception:
                info = None

            if my_gen != _podglad_gen:
                return

            if info:
                tytul = info.get('title') or url
                thumb_url = info.get('thumbnail')
                wysokosci = wyciagnij_dostepne_wysokosci(info)
                napisy_info = wyciagnij_dostepne_napisy(info)
                czas = formatuj_czas_trwania(info.get('duration'))
                autor = info.get('uploader') or info.get('extractor_key') or ""
                czesci = [p for p in [autor, f"Czas: {czas}" if czas else ""] if p]
                if napisy_info:
                    czesci.append(f"Napisy: {', '.join(list(napisy_info.keys())[:5])}")
                opis_meta = " • ".join(czesci)
            else:
                emb_data = pobierz_dane_uniwersalny_embed(url, allow_selenium=False)
                tytul = emb_data["title"]
                thumb_url = emb_data.get("thumbnail")
                wysokosci = set(emb_data.get("streams_by_height", {}).keys())
                opis_meta = "Osadzony odtwarzacz <iframe>"

        if my_gen != _podglad_gen:
            return

        pil_img = None
        if thumb_url and HAS_PIL:
            try:
                req_img = urllib.request.Request(thumb_url, headers={"User-Agent": DEFAULT_USER_AGENT})
                img_bytes = urllib.request.urlopen(req_img, timeout=6).read()
                pil_img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
            except Exception:
                pil_img = None

        if my_gen != _podglad_gen:
            return

        def zastosuj_w_gui():
            if my_gen != _podglad_gen or ostatni_podglad_url != url:
                return
            ctk_img = None
            if pil_img is not None:
                try:
                    ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(128, 72))
                except Exception:
                    ctk_img = None

            if ctk_img:
                lbl_podglad_miniatura.configure(image=ctk_img, text="")
                lbl_podglad_miniatura.image = ctk_img
            else:
                lbl_podglad_miniatura.configure(image=None, text="Podgląd")
                lbl_podglad_miniatura.image = None

            skrocony_tytul = tytul if len(tytul) <= 68 else tytul[:65] + "..."
            lbl_podglad_tytul.configure(text=skrocony_tytul or "Gotowy do pobrania")
            lbl_podglad_szczegoly.configure(text=opis_meta)

            for w in ramka_chipow_jakosci.winfo_children():
                w.destroy()

            if wysokosci:
                ctk.CTkLabel(
                    ramka_chipow_jakosci,
                    text="Dostępne:",
                    font=ctk.CTkFont(size=11, weight="bold"),
                    text_color=("gray30", "gray75")
                ).pack(side="left", padx=(0, 6))

                for h in sorted(wysokosci, reverse=True):
                    ctk.CTkButton(
                        ramka_chipow_jakosci,
                        text=f"{h}p",
                        width=48,
                        height=22,
                        font=ctk.CTkFont(size=11, weight="bold"),
                        fg_color=("#2b7de9", "#1f538d"),
                        command=lambda wys=h: wybierz_jakosc_z_podgladu(wys)
                    ).pack(side="left", padx=2)

        okno.after(0, zastosuj_w_gui)
    except Exception as err:
        err_msg = str(err)
        def blad_podgladu():
            if my_gen == _podglad_gen and ostatni_podglad_url == url:
                lbl_podglad_miniatura.configure(image=None, text="Podgląd")
                lbl_podglad_miniatura.image = None
                if jest_vk_url(url) and err_msg:
                    lbl_podglad_tytul.configure(text="VK Video — problem z dostępem")
                    lbl_podglad_szczegoly.configure(text=err_msg[:95])
                else:
                    lbl_podglad_tytul.configure(text="Gotowy do dodania do kolejki")
                    lbl_podglad_szczegoly.configure(text=url[:75])
        okno.after(0, blad_podgladu)

def aktualizuj_wyglad_opcji_wideo():
    if bool(var_retro.get()):
        chk_burn_subs.configure(
            state="normal",
            text_color=("#1a1a1a", "#DCE4EE")
        )
    else:
        chk_burn_subs.configure(
            state="disabled",
            text_color=("gray55", "gray45")
        )

    if bool(var_ogladajanime.get()):
        chk_zachowaj_oryginal.configure(
            state="normal",
            text_color=("#1a1a1a", "#DCE4EE")
        )
    else:
        if bool(var_zachowaj_oryginal.get()):
            var_zachowaj_oryginal.set(False)
        chk_zachowaj_oryginal.configure(
            state="disabled",
            text_color=("gray55", "gray45")
        )

def przelacz_analog_mode():
    aktualizuj_wyglad_opcji_wideo()
    zapisz_ustawienia()

def przelacz_ogladajanime_mode():
    aktualizuj_wyglad_opcji_wideo()
    zapisz_ustawienia()

def przelacz_zachowaj_oryginal():
    if not bool(var_ogladajanime.get()):
        var_zachowaj_oryginal.set(False)
    aktualizuj_wyglad_opcji_wideo()
    zapisz_ustawienia()

def aktualizuj_wyglad_sekcji_nazwy():
    aktywne = bool(var_wlasna_nazwa.get())
    if aktywne:
        pole_wlasnej_nazwy.configure(
            state="normal",
            fg_color=("#F9F9FA", "#343638"),
            text_color=("#1a1a1a", "#DCE4EE"),
            border_color=("#979DA2", "#565B5E")
        )
        lbl_licznik_n.configure(text_color=("#1a1a1a", "#DCE4EE"))
        entry_licznik.configure(
            state="normal",
            fg_color=("#F9F9FA", "#343638"),
            text_color=("#1a1a1a", "#DCE4EE"),
            border_color=("#979DA2", "#565B5E")
        )
        btn_licznik_plus.configure(state="normal")
        btn_licznik_minus.configure(state="normal")
        btn_reset_licznik.configure(state="normal")
    else:
        pole_wlasnej_nazwy.configure(
            state="disabled",
            fg_color=("#E0E0E0", "#232323"),
            text_color=("gray55", "gray45"),
            border_color=("#CCCCCC", "#383838")
        )
        lbl_licznik_n.configure(text_color=("gray55", "gray45"))
        entry_licznik.configure(
            state="disabled",
            fg_color=("#E0E0E0", "#232323"),
            text_color=("gray55", "gray45"),
            border_color=("#CCCCCC", "#383838")
        )
        btn_licznik_plus.configure(state="disabled")
        btn_licznik_minus.configure(state="disabled")
        btn_reset_licznik.configure(state="disabled")

def przelacz_wlasna_nazwe():
    aktualizuj_wyglad_sekcji_nazwy()
    zapisz_ustawienia()

def przelacz_zawsze_na_wierzchu():
    okno.attributes('-topmost', bool(var_wierzch.get()))
    zapisz_ustawienia()

def aktualizuj_wyglad_opoznienia():
    aktywne = bool(var_opoznienie_aktywne.get())
    if aktywne:
        entry_opoznienie.configure(
            state="normal",
            fg_color=("#F9F9FA", "#343638"),
            text_color=("#1a1a1a", "#DCE4EE"),
            border_color=("#979DA2", "#565B5E")
        )
    else:
        entry_opoznienie.configure(
            state="disabled",
            fg_color=("#E0E0E0", "#232323"),
            text_color=("gray55", "gray45"),
            border_color=("#CCCCCC", "#383838")
        )

def przelacz_opoznienie():
    aktualizuj_wyglad_opoznienia()
    _odczytaj_ui_do_state()
    zapisz_ustawienia()

def on_opoznienie_zmiana(*args):
    tekst = var_opoznienie_sekundy.get().strip()
    with lock:
        ui_state["opoznienie_sekundy"] = tekst
    zapisz_ustawienia()

def przelacz_tryb_ciemny():
    ctk.set_appearance_mode("dark" if var_ciemny.get() else "light")
    aktualizuj_wyglad_sekcji_nazwy()
    aktualizuj_wyglad_opcji_wideo()
    aktualizuj_wyglad_opoznienia()
    zapisz_ustawienia()

def zbuduj_lub_odswiez_karte_zadania(zad):
    kolory_statusu = {
        "queued": ("#546e7a", "#78909c"),
        "checking": ("#0277bd", "#29b6f6"),
        "waiting": ("#ef6c00", "#ffb74d"),
        "downloading": ("#1565c0", "#42a5f5"),
        "processing": ("#ef6c00", "#ffa726"),
        "paused": ("#8e24aa", "#ba68c8"),
        "completed": ("#2e7d32", "#66bb6a"),
        "cancelled": ("#616161", "#9e9e9e"),
        "skipped": ("#546e7a", "#78909c"),
        "error": ("#c62828", "#ef5350")
    }
    nazwy_statusu = {
        "queued": "W KOLEJCE",
        "checking": "SPRAWDZANIE",
        "waiting": "DECYZJA",
        "downloading": "POBIERANIE",
        "processing": "PRZETWARZANIE",
        "paused": "WSTRZYMANO",
        "completed": "UKOŃCZONO",
        "cancelled": "ANULOWANO",
        "skipped": "POMINIĘTO",
        "error": "BŁĄD"
    }

    if zad.id not in karty_zadan_ui:
        karta = ctk.CTkFrame(lista_kolejki_scroll, corner_radius=8)
        karta.pack(fill="x", pady=4, padx=4)

        gora = ctk.CTkFrame(karta, fg_color="transparent")
        gora.pack(fill="x", padx=10, pady=(8, 2))

        badge = ctk.CTkLabel(
            gora,
            text="",
            font=ctk.CTkFont(size=10, weight="bold"),
            corner_radius=5,
            padx=6,
            pady=1,
            text_color="white"
        )
        badge.pack(side="left", padx=(0, 8))

        lbl_tytul = ctk.CTkLabel(gora, text="", font=ctk.CTkFont(size=12, weight="bold"), anchor="w")
        lbl_tytul.pack(side="left", fill="x", expand=True)

        ramka_akcji = ctk.CTkFrame(gora, fg_color="transparent")
        ramka_akcji.pack(side="right")

        btn_pauza = ctk.CTkButton(ramka_akcji, text="⏸", width=30, height=24, font=ctk.CTkFont(size=12))
        btn_anuluj = ctk.CTkButton(ramka_akcji, text="✕", width=30, height=24, fg_color=("#c62828", "#8e0000"), hover_color="#b71c1c", font=ctk.CTkFont(size=12))
        btn_ponow = ctk.CTkButton(ramka_akcji, text="↻ Ponów", width=68, height=24, fg_color=("#1565c0", "#1976d2"), font=ctk.CTkFont(size=11, weight="bold"))
        btn_otworz = ctk.CTkButton(ramka_akcji, text="📂 Folder", width=72, height=24, fg_color=("#2e7d32", "#388e3c"), font=ctk.CTkFont(size=11, weight="bold"))
        btn_usun = ctk.CTkButton(ramka_akcji, text="🗑", width=30, height=24, fg_color=("#616161", "#424242"), font=ctk.CTkFont(size=12))

        pasek = ctk.CTkProgressBar(karta, height=8)
        pasek.pack(fill="x", padx=10, pady=(4, 4))
        pasek.set(0)

        lbl_info = ctk.CTkLabel(
            karta,
            text="",
            font=ctk.CTkFont(size=11),
            text_color=("gray30", "gray75"),
            anchor="w"
        )
        lbl_info.pack(fill="x", padx=10, pady=(0, 8))

        karty_zadan_ui[zad.id] = {
            "frame": karta,
            "badge": badge,
            "lbl_tytul": lbl_tytul,
            "btn_pauza": btn_pauza,
            "btn_anuluj": btn_anuluj,
            "btn_ponow": btn_ponow,
            "btn_otworz": btn_otworz,
            "btn_usun": btn_usun,
            "pasek": pasek,
            "lbl_info": lbl_info,
            "last_version": -1
        }

    ui = karty_zadan_ui[zad.id]
    if ui["last_version"] == zad.version:
        return
    ui["last_version"] = zad.version

    ui["badge"].configure(
        text=nazwy_statusu.get(zad.status, zad.status.upper()),
        fg_color=kolory_statusu.get(zad.status, ("#546e7a", "#78909c"))
    )
    wyswietlany_tytul = zad.title if len(zad.title) <= 56 else zad.title[:53] + "..."
    ui["lbl_tytul"].configure(text=wyswietlany_tytul)
    ui["pasek"].set(max(0.0, min(1.0, zad.progress)))
    ui["lbl_info"].configure(text=zad.status_text)

    for b in (ui["btn_pauza"], ui["btn_anuluj"], ui["btn_ponow"], ui["btn_otworz"], ui["btn_usun"]):
        b.pack_forget()

    if zad.status in ("queued", "checking", "downloading"):
        ui["btn_pauza"].configure(text="⏸", command=lambda zid=zad.id: akcja_wstrzymaj_wznow(zid))
        ui["btn_pauza"].pack(side="left", padx=2)
        ui["btn_anuluj"].configure(command=lambda zid=zad.id: akcja_anuluj_zadanie(zid))
        ui["btn_anuluj"].pack(side="left", padx=2)
    elif zad.status == "waiting":
        ui["btn_anuluj"].configure(command=lambda zid=zad.id: akcja_anuluj_zadanie(zid))
        ui["btn_anuluj"].pack(side="left", padx=2)
    elif zad.status == "processing" and zad.local_convert_path:
        ui["btn_anuluj"].configure(command=lambda zid=zad.id: akcja_anuluj_zadanie(zid))
        ui["btn_anuluj"].pack(side="left", padx=2)
    elif zad.status == "paused":
        ui["btn_pauza"].configure(text="▶", command=lambda zid=zad.id: akcja_wstrzymaj_wznow(zid))
        ui["btn_pauza"].pack(side="left", padx=2)
        ui["btn_anuluj"].configure(command=lambda zid=zad.id: akcja_anuluj_zadanie(zid))
        ui["btn_anuluj"].pack(side="left", padx=2)
    elif zad.status in ("error", "cancelled", "skipped"):
        ui["btn_ponow"].configure(command=lambda zid=zad.id: akcja_ponow_zadanie(zid))
        ui["btn_ponow"].pack(side="left", padx=2)
        ui["btn_usun"].configure(command=lambda zid=zad.id: akcja_usun_zadanie(zid))
        ui["btn_usun"].pack(side="left", padx=2)
    elif zad.status == "completed":
        ui["btn_otworz"].configure(command=lambda p=zad.output_path, k=zad.katalog: otworz_folder(p or k))
        ui["btn_otworz"].pack(side="left", padx=2)
        ui["btn_usun"].configure(command=lambda zid=zad.id: akcja_usun_zadanie(zid))
        ui["btn_usun"].pack(side="left", padx=2)

_ostatni_stan_naglowka = (None, None, "")
_ostatni_stan_ponow = (0, 0)

def aktualizuj_gui():
    global _ostatni_stan_naglowka, _status_tymczasowy_tekst, _ostatni_stan_ponow
    teraz = time.time()
    with lock:
        akt = aktywne_pobierania
        kol = w_kolejce
        kopia_zadan = [wszystkie_zadania[zid] for zid in kolejnosc_zadan if zid in wszystkie_zadania]
        msg_tymcz = _status_tymczasowy_tekst if teraz < _status_tymczasowy_do else ""
        liczba_blednych = sum(1 for z in kopia_zadan if z.status == "error")
        liczba_anulowanych = sum(1 for z in kopia_zadan if z.status == "cancelled")
        stan_ponow = (liczba_blednych, liczba_anulowanych)

    if (akt, kol, msg_tymcz) != _ostatni_stan_naglowka:
        _ostatni_stan_naglowka = (akt, kol, msg_tymcz)
        if msg_tymcz:
            status_ogolny.configure(
                text=msg_tymcz,
                text_color=("#1565c0", "#42a5f5")
            )
        elif akt == 0 and kol == 0:
            status_ogolny.configure(
                text="Gotowe do pracy • Brak aktywnych zadań",
                text_color=("#2e7d32", "#66bb6a")
            )
        else:
            status_ogolny.configure(
                text=f"Aktywne zadania: {akt}  |  W kolejce: {kol}",
                text_color=("#1565c0", "#42a5f5")
            )

    if stan_ponow != _ostatni_stan_ponow:
        _ostatni_stan_ponow = stan_ponow
        lacznie_ponow = liczba_blednych + liczba_anulowanych
        if lacznie_ponow > 0:
            etyk_ponow = (
                f"↻ Ponów wszystkie ({lacznie_ponow})"
                if liczba_anulowanych > 0
                else f"↻ Ponów błędne ({lacznie_ponow})"
            )
            btn_ponow_bledne.configure(text=etyk_ponow)
            btn_ponow_bledne.pack(side="left", padx=(0, 8), before=btn_wyczysc_zakonczone)
        else:
            btn_ponow_bledne.pack_forget()

    for zad in kopia_zadan:
        zbuduj_lub_odswiez_karte_zadania(zad)

    okno.after(250, aktualizuj_gui)

# --- PRZECHWYTYWANIE LINKU Z PRZEGLĄDARKI PRZEZ KOMBINACJĘ KLAWISZY + KLIK ---
_alt_klik_aktywny = False
_alt_klik_kolejka = queue.Queue()
_alt_hook_handle = None
_alt_kbd_hook_handle = None
_alt_hook_thread = None
_alt_hook_thread_id = 0
_alt_mouse_proc_ref = None
_alt_kbd_proc_ref = None
_alt_swallow_up_msg = 0
_alt_swallow_up_xbtn = 0
_fn_key_down = False
_alt_worker_started = False
_wlasne_root_hwnd = 0
_win32_api_init_done = False

_przechwytywanie_cfg = {
    "modyfikatory": list(zapisane_ustawienia.get("przechwytywanie_modyfikatory", ["Alt"])),
    "przycisk": zapisane_ustawienia.get("przechwytywanie_przycisk", "left"),
    "blokuj_klik": bool(zapisane_ustawienia.get("przechwytywanie_blokuj_klik", True)),
}

_PRZEGLADARKI_EXE = {
    "chrome.exe", "msedge.exe", "firefox.exe", "brave.exe",
    "opera.exe", "opera_gx.exe", "vivaldi.exe", "chromium.exe",
    "waterfox.exe", "librewolf.exe", "floorp.exe", "zen.exe",
    "thorium.exe", "yandex.exe", "browser.exe"
}

def _inicjuj_win32_api():
    global _win32_api_init_done
    if _win32_api_init_done or os.name != 'nt':
        return
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32

        kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
        kernel32.GetModuleHandleW.restype = ctypes.c_void_p
        kernel32.GetCurrentThreadId.argtypes = []
        kernel32.GetCurrentThreadId.restype = wintypes.DWORD
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.QueryFullProcessImageNameW.argtypes = [
            wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)
        ]
        kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL

        user32.WindowFromPoint.argtypes = [wintypes.POINT]
        user32.WindowFromPoint.restype = wintypes.HWND
        user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
        user32.GetAncestor.restype = wintypes.HWND
        user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        user32.GetWindowThreadProcessId.restype = wintypes.DWORD
        user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        user32.GetClassNameW.restype = ctypes.c_int
        user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
        user32.GetAsyncKeyState.restype = ctypes.c_short
        user32.SetWindowsHookExW.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD]
        user32.SetWindowsHookExW.restype = wintypes.HHOOK
        user32.UnhookWindowsHookEx.argtypes = [wintypes.HHOOK]
        user32.UnhookWindowsHookEx.restype = wintypes.BOOL
        user32.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
        user32.CallNextHookEx.restype = ctypes.c_ssize_t
        user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        user32.PostThreadMessageW.restype = wintypes.BOOL
        user32.SetForegroundWindow.argtypes = [wintypes.HWND]
        user32.SetForegroundWindow.restype = wintypes.BOOL
        user32.GetClipboardSequenceNumber.argtypes = []
        user32.GetClipboardSequenceNumber.restype = wintypes.DWORD
        user32.SendInput.argtypes = [wintypes.UINT, ctypes.c_void_p, ctypes.c_int]
        user32.SendInput.restype = wintypes.UINT
        _win32_api_init_done = True
    except Exception:
        pass

def _jest_oknem_przegladarki_win(root_hwnd):
    if os.name != 'nt' or not root_hwnd:
        return False
    _inicjuj_win32_api()
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        pid = wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(wintypes.HWND(root_hwnd), ctypes.byref(pid))
        if pid.value:
            h_proc = kernel32.OpenProcess(0x1000, False, pid.value)
            if h_proc:
                try:
                    buf = ctypes.create_unicode_buffer(512)
                    sz = wintypes.DWORD(512)
                    if kernel32.QueryFullProcessImageNameW(h_proc, 0, buf, ctypes.byref(sz)):
                        exe = os.path.basename(buf.value).lower()
                        if exe in _PRZEGLADARKI_EXE:
                            return True
                finally:
                    kernel32.CloseHandle(h_proc)
        cls_buf = ctypes.create_unicode_buffer(128)
        user32.GetClassNameW(wintypes.HWND(root_hwnd), cls_buf, 128)
        cls_name = cls_buf.value
        return cls_name.startswith("Chrome_WidgetWin") or cls_name == "MozillaWindowClass"
    except Exception:
        return False

def _normalizuj_url_z_paska_chrome(tekst):
    if not tekst:
        return None
    czysty = tekst.strip()
    if not czysty or any(c.isspace() for c in czysty):
        return None
    if re.match(r'^https?://', czysty, re.IGNORECASE):
        return czysty
    if re.match(r'^(?:[a-z0-9-]+\.)+[a-z]{2,}(?::\d+)?(?:/[^\s]*)?$', czysty, re.IGNORECASE):
        return "https://" + czysty
    return None

def _wyciagnij_url_uia_pod_kursorem(pt_x, pt_y, root_hwnd=0):
    if os.name != 'nt':
        return None

    class _VARIANT(ctypes.Structure):
        _fields_ = [
            ("vt", ctypes.c_ushort),
            ("wReserved1", ctypes.c_ushort),
            ("wReserved2", ctypes.c_ushort),
            ("wReserved3", ctypes.c_ushort),
            ("val1", ctypes.c_void_p),
            ("val2", ctypes.c_void_p),
        ]

    class _GUID(ctypes.Structure):
        _fields_ = [
            ("Data1", ctypes.c_uint32),
            ("Data2", ctypes.c_uint16),
            ("Data3", ctypes.c_uint16),
            ("Data4", ctypes.c_ubyte * 8),
        ]

    def _make_guid(guid_str):
        import uuid
        u = uuid.UUID(guid_str)
        b = u.bytes_le
        g = _GUID()
        ctypes.memmove(ctypes.byref(g), b, 16)
        return g

    def _vtbl(ptr, index, restype, *argtypes):
        vtbl_ptr = ctypes.cast(ptr, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
        func_addr = vtbl_ptr[index]
        proto = ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)
        return proto(func_addr)

    ole32 = ctypes.windll.ole32
    oleaut32 = ctypes.windll.oleaut32
    com_init = False
    uia = ctypes.c_void_p()
    walker = ctypes.c_void_p()
    current = ctypes.c_void_p()
    win_el = ctypes.c_void_p()
    ctrl_walker = ctypes.c_void_p()

    def _pobierz_str_prop(el_ptr, prop_id):
        get_prop = _vtbl(el_ptr, 10, ctypes.c_long, ctypes.c_int, ctypes.POINTER(_VARIANT))
        var_val = _VARIANT()
        wynik = None
        if get_prop(el_ptr, prop_id, ctypes.byref(var_val)) == 0:
            if var_val.vt == 8 and var_val.val1:
                wynik = ctypes.wstring_at(var_val.val1).strip()
            oleaut32.VariantClear(ctypes.byref(var_val))
        return wynik

    def _pobierz_int_prop(el_ptr, prop_id):
        get_prop = _vtbl(el_ptr, 10, ctypes.c_long, ctypes.c_int, ctypes.POINTER(_VARIANT))
        var_ct = _VARIANT()
        wynik = 0
        if get_prop(el_ptr, prop_id, ctypes.byref(var_ct)) == 0:
            if var_ct.vt in (3, 22, 19) and var_ct.val1 is not None:
                wynik = int(ctypes.c_int32(var_ct.val1).value)
            oleaut32.VariantClear(ctypes.byref(var_ct))
        return wynik

    try:
        hr_init = ole32.CoInitializeEx(None, 0x2)
        if hr_init in (0, 1):
            com_init = True

        clsid_uia = _make_guid("FF48DBA4-60EF-4201-AA87-54103EEF594E")
        iid_uia = _make_guid("30CBE57D-D9D0-452A-AB13-7AC5AC4825EE")
        hr = ole32.CoCreateInstance(
            ctypes.byref(clsid_uia), None, 1, ctypes.byref(iid_uia), ctypes.byref(uia)
        )
        if hr != 0 or not uia.value:
            return None

        element_from_point = _vtbl(uia, 7, ctypes.c_long, wintypes.POINT, ctypes.POINTER(ctypes.c_void_p))
        if element_from_point(uia, wintypes.POINT(pt_x, pt_y), ctypes.byref(current)) == 0 and current.value:
            get_raw_walker = _vtbl(uia, 16, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))
            has_walker = (get_raw_walker(uia, ctypes.byref(walker)) == 0 and bool(walker.value))

            doc_url = None
            for _ in range(32):
                if not current.value:
                    break
                ctype = _pobierz_int_prop(current, 30003)
                val_str = _pobierz_str_prop(current, 30045) or _pobierz_str_prop(current, 30093)

                if val_str and re.match(r'^https?://', val_str, re.IGNORECASE):
                    if ctype == 50005:
                        return val_str
                    if ctype == 50030 and not doc_url:
                        doc_url = val_str
                        break

                if not has_walker:
                    break
                parent = ctypes.c_void_p()
                get_parent = _vtbl(walker, 3, ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))
                hr_p = get_parent(walker, current, ctypes.byref(parent))
                _vtbl(current, 2, ctypes.c_ulong)(current)
                current = parent
                if hr_p != 0 or not current.value:
                    break

            if doc_url:
                return doc_url

        if root_hwnd:
            el_from_hwnd = _vtbl(uia, 6, ctypes.c_long, wintypes.HWND, ctypes.POINTER(ctypes.c_void_p))
            get_ctrl_walker = _vtbl(uia, 14, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))
            if (
                el_from_hwnd(uia, wintypes.HWND(root_hwnd), ctypes.byref(win_el)) == 0
                and win_el.value
                and get_ctrl_walker(uia, ctypes.byref(ctrl_walker)) == 0
                and ctrl_walker.value
            ):
                get_first_child = _vtbl(ctrl_walker, 4, ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))
                get_next_sib = _vtbl(ctrl_walker, 6, ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))

                bfs = [(win_el, 0)]
                win_el = ctypes.c_void_p()
                kandydat_bez_schematu = None
                odwiedzone = 0
                try:
                    while bfs and odwiedzone < 80:
                        node, depth = bfs.pop(0)
                        odwiedzone += 1
                        try:
                            ctype = _pobierz_int_prop(node, 30003)
                            if ctype == 50004:  # UIA_EditControlTypeId (Chrome/Edge/Firefox Omnibox)
                                val_edit = _pobierz_str_prop(node, 30045) or _pobierz_str_prop(node, 30093)
                                norm_url = _normalizuj_url_z_paska_chrome(val_edit)
                                if norm_url:
                                    if val_edit and re.match(r'^https?://', val_edit.strip(), re.IGNORECASE):
                                        return norm_url
                                    if not kandydat_bez_schematu:
                                        kandydat_bez_schematu = norm_url
                            elif ctype == 50030 and not kandydat_bez_schematu:  # Document
                                val_doc = _pobierz_str_prop(node, 30045) or _pobierz_str_prop(node, 30093)
                                if val_doc and re.match(r'^https?://', val_doc, re.IGNORECASE):
                                    return val_doc

                            if depth < 7 and ctype != 50030:
                                child = ctypes.c_void_p()
                                if get_first_child(ctrl_walker, node, ctypes.byref(child)) == 0 and child.value:
                                    bfs.append((child, depth + 1))
                                    prev = child
                                    for _ in range(25):
                                        sib = ctypes.c_void_p()
                                        if get_next_sib(ctrl_walker, prev, ctypes.byref(sib)) != 0 or not sib.value:
                                            break
                                        bfs.append((sib, depth + 1))
                                        prev = sib
                        finally:
                            try:
                                _vtbl(node, 2, ctypes.c_ulong)(node)
                            except Exception:
                                pass
                finally:
                    for rem, _ in bfs:
                        try:
                            _vtbl(rem, 2, ctypes.c_ulong)(rem)
                        except Exception:
                            pass

                if kandydat_bez_schematu:
                    return kandydat_bez_schematu
        return None
    except Exception:
        return None
    finally:
        for obj in (ctrl_walker, win_el, current, walker, uia):
            try:
                if obj.value:
                    _vtbl(obj, 2, ctypes.c_ulong)(obj)
            except Exception:
                pass
        if com_init:
            try:
                ole32.CoUninitialize()
            except Exception:
                pass

def _odczytaj_schowek_win():
    if os.name != 'nt':
        return None
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    if not user32.OpenClipboard(None):
        return None
    try:
        handle = user32.GetClipboardData(13)
        if not handle:
            return None
        ptr = kernel32.GlobalLock(handle)
        if not ptr:
            return None
        try:
            return ctypes.wstring_at(ptr)
        finally:
            kernel32.GlobalUnlock(handle)
    except Exception:
        return None
    finally:
        try:
            user32.CloseClipboard()
        except Exception:
            pass

def _zapisz_schowek_win(tekst):
    if os.name != 'nt' or tekst is None:
        return
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    if not user32.OpenClipboard(None):
        return
    try:
        user32.EmptyClipboard()
        data = (tekst + "\0").encode("utf-16-le")
        h_mem = kernel32.GlobalAlloc(0x0042, len(data))
        if not h_mem:
            return
        ptr = kernel32.GlobalLock(h_mem)
        if ptr:
            ctypes.memmove(ptr, data, len(data))
            kernel32.GlobalUnlock(h_mem)
            user32.SetClipboardData(13, h_mem)
    except Exception:
        pass
    finally:
        try:
            user32.CloseClipboard()
        except Exception:
            pass

def _wyslij_klawisz_ctrl_sendinput(vk_code):
    if os.name != 'nt':
        return
    user32 = ctypes.windll.user32

    class _KEYBDINPUT(ctypes.Structure):
        _fields_ = [
            ("wVk", wintypes.WORD),
            ("wScan", wintypes.WORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    class _MOUSEINPUT(ctypes.Structure):
        _fields_ = [
            ("dx", wintypes.LONG),
            ("dy", wintypes.LONG),
            ("mouseData", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    class _INPUT_UNION(ctypes.Union):
        _fields_ = [("mi", _MOUSEINPUT), ("ki", _KEYBDINPUT)]

    class _INPUT(ctypes.Structure):
        _fields_ = [("type", wintypes.DWORD), ("u", _INPUT_UNION)]

    arr = (_INPUT * 4)()
    keys = [(0x11, 0), (vk_code, 0), (vk_code, 2), (0x11, 2)]
    for i, (vk, fl) in enumerate(keys):
        arr[i].type = 1
        arr[i].u.ki.wVk = vk
        arr[i].u.ki.dwFlags = fl
    user32.SendInput(4, arr, ctypes.sizeof(_INPUT))

def _pobierz_url_przez_pasek_adresu(root_hwnd):
    if os.name != 'nt' or not root_hwnd:
        return None
    _inicjuj_win32_api()
    user32 = ctypes.windll.user32
    for _ in range(45):
        alt_d = bool(user32.GetAsyncKeyState(0x12) & 0x8000)
        ctrl_d = bool(user32.GetAsyncKeyState(0x11) & 0x8000)
        shift_d = bool(user32.GetAsyncKeyState(0x10) & 0x8000)
        if not (alt_d or ctrl_d or shift_d or _fn_key_down):
            break
        time.sleep(0.025)

    poprzedni_schowek = _odczytaj_schowek_win()
    try:
        _zapisz_schowek_win("")
        seq_przed = user32.GetClipboardSequenceNumber()
        user32.SetForegroundWindow(wintypes.HWND(root_hwnd))
        time.sleep(0.06)

        _wyslij_klawisz_ctrl_sendinput(0x4C)  # Ctrl+L
        time.sleep(0.08)
        _wyslij_klawisz_ctrl_sendinput(0x43)  # Ctrl+C

        for _ in range(15):
            if user32.GetClipboardSequenceNumber() != seq_przed:
                break
            time.sleep(0.02)

        skopiowany = (_odczytaj_schowek_win() or "").strip()
        if re.match(r'^https?://', skopiowany, re.IGNORECASE):
            return skopiowany
        return None
    except Exception:
        return None
    finally:
        if poprzedni_schowek is not None:
            _zapisz_schowek_win(poprzedni_schowek)

def _dodaj_przechwycony_link_alt(url):
    global _status_tymczasowy_tekst, _status_tymczasowy_do
    if not url:
        return
    czysty = url.strip()
    if not re.match(r'^https?://', czysty, re.IGNORECASE):
        return

    obecny = pole_linkow.get("1.0", "end").strip()
    istniejace = parsuj_liste_linkow(obecny)
    if not istniejace or istniejace[-1] != czysty:
        if obecny and not obecny.endswith(","):
            pole_linkow.insert("end", ", " + czysty)
        elif obecny:
            pole_linkow.insert("end", " " + czysty)
        else:
            pole_linkow.insert("end", czysty)
        try:
            pole_linkow.see("end")
        except Exception:
            pass

    etykieta = formatuj_etykiete_przechwywania(
        _przechwytywanie_cfg["modyfikatory"],
        _przechwytywanie_cfg["przycisk"],
        krotka=True
    )
    komunikat_status = f"Przechwycono link ({etykieta}): {czysty[:60]}"
    with lock:
        _status_tymczasowy_tekst = komunikat_status
        _status_tymczasowy_do = time.time() + 3.5
    try:
        status_ogolny.configure(text=komunikat_status, text_color=("#1565c0", "#42a5f5"))
    except Exception:
        pass

    zaplanuj_podglad_linku()

def _watek_ekstrakcji_alt_klik():
    while True:
        pt_x, pt_y, root_hwnd = _alt_klik_kolejka.get()
        try:
            url = _wyciagnij_url_uia_pod_kursorem(pt_x, pt_y, root_hwnd=root_hwnd)
            if not url:
                url = _pobierz_url_przez_pasek_adresu(root_hwnd)
            if url:
                okno.after(0, lambda u=url: _dodaj_przechwycony_link_alt(u))
        except Exception:
            pass

def _uruchom_lub_zatrzymaj_alt_klik(wlaczone):
    global _alt_klik_aktywny, _alt_hook_thread, _alt_hook_handle, _alt_kbd_hook_handle, _alt_hook_thread_id
    global _alt_mouse_proc_ref, _alt_kbd_proc_ref, _alt_swallow_up_msg, _alt_swallow_up_xbtn
    global _fn_key_down, _alt_worker_started, _wlasne_root_hwnd

    if os.name != 'nt':
        _alt_klik_aktywny = False
        _fn_key_down = False
        return

    _inicjuj_win32_api()
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    if not wlaczone:
        _alt_klik_aktywny = False
        _alt_swallow_up_msg = 0
        _alt_swallow_up_xbtn = 0
        _fn_key_down = False
        if _alt_hook_thread_id:
            try:
                user32.PostThreadMessageW(_alt_hook_thread_id, 0x0012, 0, 0)
            except Exception:
                pass
        return

    try:
        okno.update_idletasks()
        hwnd_wlasne = wintypes.HWND(okno.winfo_id())
        anc = user32.GetAncestor(hwnd_wlasne, 2)
        _wlasne_root_hwnd = int(anc or okno.winfo_id() or 0)
    except Exception:
        _wlasne_root_hwnd = 0

    if not _alt_worker_started:
        _alt_worker_started = True
        threading.Thread(target=_watek_ekstrakcji_alt_klik, daemon=True).start()

    _alt_klik_aktywny = True
    if _alt_hook_thread and _alt_hook_thread.is_alive():
        return

    class _MSLLHOOKSTRUCT(ctypes.Structure):
        _fields_ = [
            ("pt", wintypes.POINT),
            ("mouseData", wintypes.DWORD),
            ("flags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    class _KBDLLHOOKSTRUCT(ctypes.Structure):
        _fields_ = [
            ("vkCode", wintypes.DWORD),
            ("scanCode", wintypes.DWORD),
            ("flags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_size_t),
        ]

    HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)

    def _low_level_keyboard_proc(nCode, wParam, lParam):
        global _fn_key_down
        try:
            if nCode >= 0 and _alt_klik_aktywny:
                kb = ctypes.cast(lParam, ctypes.POINTER(_KBDLLHOOKSTRUCT)).contents
                vk = int(kb.vkCode)
                sc = int(kb.scanCode)
                fl = int(kb.flags)
                jest_fn = (vk == 0xFF) or (vk == 0 and sc in (0x63, 0x163)) or (sc == 0x63 and (fl & 0x01) and vk in (0, 0xFF))
                if jest_fn:
                    if wParam in (0x0100, 0x0104):
                        _fn_key_down = True
                    elif wParam in (0x0101, 0x0105):
                        _fn_key_down = False
        except Exception:
            pass
        return user32.CallNextHookEx(_alt_kbd_hook_handle, nCode, wParam, lParam)

    def _low_level_mouse_proc(nCode, wParam, lParam):
        global _alt_swallow_up_msg, _alt_swallow_up_xbtn
        try:
            if nCode >= 0 and _alt_klik_aktywny:
                if _alt_swallow_up_msg and wParam == _alt_swallow_up_msg:
                    if _alt_swallow_up_msg == 0x020C:
                        ms_up = ctypes.cast(lParam, ctypes.POINTER(_MSLLHOOKSTRUCT)).contents
                        xbtn_up = (int(ms_up.mouseData) >> 16) & 0xFFFF
                        if _alt_swallow_up_xbtn and xbtn_up != _alt_swallow_up_xbtn:
                            return user32.CallNextHookEx(_alt_hook_handle, nCode, wParam, lParam)
                    _alt_swallow_up_msg = 0
                    _alt_swallow_up_xbtn = 0
                    return 1

                przycisk_cfg = _przechwytywanie_cfg["przycisk"]
                mapa_msg = {
                    "left": (0x0201, 0x0202, 0),
                    "right": (0x0204, 0x0205, 0),
                    "middle": (0x0207, 0x0208, 0),
                    "xbutton1": (0x020B, 0x020C, 1),
                    "xbutton2": (0x020B, 0x020C, 2),
                }
                down_msg, up_msg, req_xbtn = mapa_msg.get(przycisk_cfg, (0x0201, 0x0202, 0))
                if wParam == down_msg:
                    ms = ctypes.cast(lParam, ctypes.POINTER(_MSLLHOOKSTRUCT)).contents
                    if req_xbtn:
                        xbtn = (int(ms.mouseData) >> 16) & 0xFFFF
                        if xbtn != req_xbtn:
                            return user32.CallNextHookEx(_alt_hook_handle, nCode, wParam, lParam)
                    mods_cfg = _przechwytywanie_cfg["modyfikatory"]
                    if _dopasuj_modyfikatory_win(
                        mods_cfg,
                        lambda vk: bool(user32.GetAsyncKeyState(vk) & 0x8000),
                        _fn_key_down
                    ):
                        hwnd = user32.WindowFromPoint(ms.pt)
                        root_hwnd = int((user32.GetAncestor(hwnd, 2) if hwnd else None) or hwnd or 0)
                        if root_hwnd and root_hwnd != _wlasne_root_hwnd and _jest_oknem_przegladarki_win(root_hwnd):
                            _alt_klik_kolejka.put((int(ms.pt.x), int(ms.pt.y), root_hwnd))
                            if _przechwytywanie_cfg["blokuj_klik"]:
                                _alt_swallow_up_msg = up_msg
                                _alt_swallow_up_xbtn = req_xbtn
                                return 1
        except Exception:
            pass
        return user32.CallNextHookEx(_alt_hook_handle, nCode, wParam, lParam)

    _alt_mouse_proc_ref = HOOKPROC(_low_level_mouse_proc)
    _alt_kbd_proc_ref = HOOKPROC(_low_level_keyboard_proc)
    hook_started_ev = threading.Event()
    hook_ok = [False]

    def _petla_haka():
        global _alt_hook_handle, _alt_kbd_hook_handle, _alt_hook_thread_id, _fn_key_down
        _alt_hook_thread_id = kernel32.GetCurrentThreadId()
        proc_ptr = ctypes.cast(_alt_mouse_proc_ref, ctypes.c_void_p)
        kbd_ptr = ctypes.cast(_alt_kbd_proc_ref, ctypes.c_void_p)
        _alt_hook_handle = user32.SetWindowsHookExW(14, proc_ptr, None, 0)
        if not _alt_hook_handle:
            h_mod = kernel32.GetModuleHandleW(None)
            _alt_hook_handle = user32.SetWindowsHookExW(14, proc_ptr, h_mod, 0)
        if not _alt_hook_handle:
            _alt_hook_thread_id = 0
            hook_started_ev.set()
            return

        _alt_kbd_hook_handle = user32.SetWindowsHookExW(13, kbd_ptr, None, 0)
        if not _alt_kbd_hook_handle:
            h_mod = kernel32.GetModuleHandleW(None)
            _alt_kbd_hook_handle = user32.SetWindowsHookExW(13, kbd_ptr, h_mod, 0)

        hook_ok[0] = True
        hook_started_ev.set()
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        for h_hk in (_alt_hook_handle, _alt_kbd_hook_handle):
            if h_hk:
                try:
                    user32.UnhookWindowsHookEx(h_hk)
                except Exception:
                    pass
        _alt_hook_handle = None
        _alt_kbd_hook_handle = None
        _alt_hook_thread_id = 0
        _fn_key_down = False

    _alt_hook_thread = threading.Thread(target=_petla_haka, daemon=True)
    _alt_hook_thread.start()
    hook_started_ev.wait(timeout=1.5)
    if not hook_ok[0]:
        _alt_klik_aktywny = False
        return False
    return True

def przelacz_alt_klik():
    wl = bool(var_alt_klik.get())
    if wl and os.name != 'nt':
        var_alt_klik.set(False)
        pokaz_komunikat(
            "Informacja",
            "Funkcja dostępna tylko w Windows",
            "Przechwytywanie linków przez kombinację klawiszy i kliknięcie wideo w przeglądarce działa na systemie Windows.",
            typ="info"
        )
    else:
        ok = _uruchom_lub_zatrzymaj_alt_klik(wl)
        if wl and ok is False:
            var_alt_klik.set(False)
            pokaz_komunikat(
                "Błąd",
                "Nie udało się uruchomić przechwytywania",
                "System Windows nie zezwolił na rejestrację globalnego skrótu myszy (spróbuj uruchomić aplikację ponownie).",
                typ="blad"
            )
    zapisz_ustawienia()

def otworz_ustawienia_przechwytywania():
    if not dialog_lock.acquire(blocking=False):
        return

    okno_cfg = ctk.CTkToplevel(okno)
    okno_cfg.title("Ustawienia skrótu przechwytywania wideo")
    okno_cfg.geometry("540x515")
    okno_cfg.resizable(False, False)
    okno_cfg.transient(okno)
    ustaw_ikone_okna(okno_cfg)

    mods_akt, prz_akt = normalizuj_ustawienia_przechwytywania(
        _przechwytywanie_cfg["modyfikatory"],
        _przechwytywanie_cfg["przycisk"]
    )
    vars_modyfikatory = {m: tk.BooleanVar(value=(m in mods_akt)) for m in DOZWOLONE_MODYFIKATORY_PRZECHW}
    var_przycisk = tk.StringVar(value=prz_akt)
    var_blokuj = tk.BooleanVar(value=bool(_przechwytywanie_cfg["blokuj_klik"]))

    ctk.CTkLabel(
        okno_cfg,
        text="Konfiguracja przechwytywania linku z przeglądarki",
        font=ctk.CTkFont(size=15, weight="bold")
    ).pack(anchor="w", padx=18, pady=(14, 2))

    ctk.CTkLabel(
        okno_cfg,
        text="Wybierz kombinację klawiszy i przycisk myszy dla kliknięcia wideo w Chrome/Firefox/Edge.",
        font=ctk.CTkFont(size=11),
        text_color=("gray35", "gray70"),
        wraplength=500,
        justify="left"
    ).pack(anchor="w", padx=18, pady=(0, 10))

    ramka_presety = ctk.CTkFrame(okno_cfg, corner_radius=8)
    ramka_presety.pack(fill="x", padx=18, pady=(0, 10))
    ctk.CTkLabel(
        ramka_presety,
        text="Szybkie presety:",
        font=ctk.CTkFont(size=12, weight="bold")
    ).pack(anchor="w", padx=12, pady=(8, 4))

    wiersz_presety = ctk.CTkFrame(ramka_presety, fg_color="transparent")
    wiersz_presety.pack(fill="x", padx=10, pady=(0, 8))

    lbl_podglad_skrotu = ctk.CTkLabel(
        okno_cfg,
        text="",
        font=ctk.CTkFont(size=12, weight="bold"),
        text_color=("#1565c0", "#42a5f5")
    )

    def _zbierz_wybrane_modyfikatory():
        return [m for m in DOZWOLONE_MODYFIKATORY_PRZECHW if vars_modyfikatory[m].get()]

    def _odswiez_podglad(*_):
        wybrane = _zbierz_wybrane_modyfikatory()
        prz_wyb = var_przycisk.get()
        if not wybrane and prz_wyb not in ("xbutton1", "xbutton2"):
            lbl_podglad_skrotu.configure(
                text="Wybierz klawisz modyfikujący lub przycisk boczny myszy (Boczny 1 / Boczny 2)",
                text_color=("#c62828", "#ef5350")
            )
        else:
            tekst_komb = formatuj_etykiete_przechwytywania(wybrane, prz_wyb, krotka=True)
            lbl_podglad_skrotu.configure(
                text=f"Wybrana kombinacja: {tekst_komb}",
                text_color=("#1565c0", "#42a5f5")
            )

    def _ustaw_preset(mods_list, btn_name):
        for m, v_m in vars_modyfikatory.items():
            v_m.set(m in mods_list)
        var_przycisk.set(btn_name)
        _odswiez_podglad()

    presety = [
        ("Alt + Klik", ["Alt"], "left"),
        ("Prawy Ctrl", ["Prawy Ctrl"], "left"),
        ("Prawy Alt", ["Prawy Alt"], "left"),
        ("Prawy Shift", ["Prawy Shift"], "left"),
        ("Boczny 1", [], "xbutton1"),
        ("Boczny 2", [], "xbutton2"),
    ]
    for etyk, m_lst, b_nm in presety:
        ctk.CTkButton(
            wiersz_presety,
            text=etyk,
            width=78,
            height=24,
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=("#e0e0e0", "#3a3d42"),
            hover_color=("#cfcfcf", "#4b4f56"),
            text_color=("#1a1a1a", "#DCE4EE"),
            command=lambda ml=m_lst, bn=b_nm: _ustaw_preset(ml, bn)
        ).pack(side="left", padx=2)

    ramka_mods = ctk.CTkFrame(okno_cfg, corner_radius=8)
    ramka_mods.pack(fill="x", padx=18, pady=(0, 10))
    ctk.CTkLabel(
        ramka_mods,
        text="Klawisze modyfikujące (opcjonalne przy przyciskach bocznych myszy):",
        font=ctk.CTkFont(size=12, weight="bold")
    ).pack(anchor="w", padx=12, pady=(8, 4))

    wiersz_mods_1 = ctk.CTkFrame(ramka_mods, fg_color="transparent")
    wiersz_mods_1.pack(fill="x", padx=12, pady=(0, 4))
    for txt_m in ("Ctrl", "Prawy Ctrl", "Alt", "Prawy Alt"):
        ctk.CTkCheckBox(
            wiersz_mods_1,
            text=txt_m,
            variable=vars_modyfikatory[txt_m],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=_odswiez_podglad
        ).pack(side="left", padx=(0, 16))

    wiersz_mods_2 = ctk.CTkFrame(ramka_mods, fg_color="transparent")
    wiersz_mods_2.pack(fill="x", padx=12, pady=(0, 4))
    for txt_m in ("Shift", "Prawy Shift", "Fn"):
        ctk.CTkCheckBox(
            wiersz_mods_2,
            text=txt_m,
            variable=vars_modyfikatory[txt_m],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=_odswiez_podglad
        ).pack(side="left", padx=(0, 16))

    ctk.CTkLabel(
        ramka_mods,
        text="Uwaga: część laptopów obsługuje Fn wyłącznie sprzętowo (bez zdarzeń dla Windows).",
        font=ctk.CTkFont(size=10),
        text_color=("gray40", "gray65")
    ).pack(anchor="w", padx=12, pady=(0, 6))

    ramka_mysz = ctk.CTkFrame(okno_cfg, corner_radius=8)
    ramka_mysz.pack(fill="x", padx=18, pady=(0, 10))
    ctk.CTkLabel(
        ramka_mysz,
        text="Przycisk myszy:",
        font=ctk.CTkFont(size=12, weight="bold")
    ).pack(anchor="w", padx=12, pady=(8, 4))

    wiersz_mysz_1 = ctk.CTkFrame(ramka_mysz, fg_color="transparent")
    wiersz_mysz_1.pack(fill="x", padx=12, pady=(0, 4))
    for etyk_b, val_b in (("Lewy (LPM)", "left"), ("Środkowy (ŚPM)", "middle"), ("Prawy (PPM)", "right")):
        ctk.CTkRadioButton(
            wiersz_mysz_1,
            text=etyk_b,
            variable=var_przycisk,
            value=val_b,
            font=ctk.CTkFont(size=12),
            command=_odswiez_podglad
        ).pack(side="left", padx=(0, 16))

    wiersz_mysz_2 = ctk.CTkFrame(ramka_mysz, fg_color="transparent")
    wiersz_mysz_2.pack(fill="x", padx=12, pady=(0, 8))
    for etyk_b, val_b in (("Boczny 1 (X1)", "xbutton1"), ("Boczny 2 (X2)", "xbutton2")):
        ctk.CTkRadioButton(
            wiersz_mysz_2,
            text=etyk_b,
            variable=var_przycisk,
            value=val_b,
            font=ctk.CTkFont(size=12),
            command=_odswiez_podglad
        ).pack(side="left", padx=(0, 16))

    ctk.CTkCheckBox(
        okno_cfg,
        text="Blokuj kliknięcie w przeglądarce (zapobiega zapisywaniu strony / cofaniu karty)",
        variable=var_blokuj,
        font=ctk.CTkFont(size=11)
    ).pack(anchor="w", padx=18, pady=(0, 8))

    lbl_podglad_skrotu.pack(anchor="w", padx=18, pady=(0, 10))
    _odswiez_podglad()

    def _zamknij_cfg():
        zamknij_okno_modalne(okno_cfg)
        try:
            dialog_lock.release()
        except Exception:
            pass

    def _zapisz_cfg():
        wybrane = _zbierz_wybrane_modyfikatory()
        prz_wyb = var_przycisk.get()
        if not wybrane and prz_wyb not in ("xbutton1", "xbutton2"):
            return
        mods_norm, btn_norm = normalizuj_ustawienia_przechwytywania(wybrane, prz_wyb)
        _przechwytywanie_cfg["modyfikatory"] = mods_norm
        _przechwytywanie_cfg["przycisk"] = btn_norm
        _przechwytywanie_cfg["blokuj_klik"] = bool(var_blokuj.get())

        sw_alt_klik.configure(text=formatuj_etykiete_przechwytywania(mods_norm, btn_norm, krotka=False))
        zapisz_ustawienia()
        if bool(var_alt_klik.get()) and os.name == 'nt':
            _uruchom_lub_zatrzymaj_alt_klik(True)
        _zamknij_cfg()

    wiersz_btn = ctk.CTkFrame(okno_cfg, fg_color="transparent")
    wiersz_btn.pack(fill="x", padx=18, pady=(2, 12))
    ctk.CTkButton(
        wiersz_btn,
        text="Zapisz",
        width=110,
        height=30,
        font=ctk.CTkFont(size=12, weight="bold"),
        command=_zapisz_cfg
    ).pack(side="right", padx=(8, 0))
    ctk.CTkButton(
        wiersz_btn,
        text="Anuluj",
        width=90,
        height=30,
        fg_color=("#757575", "#424242"),
        command=_zamknij_cfg
    ).pack(side="right")

    okno_cfg.protocol("WM_DELETE_WINDOW", _zamknij_cfg)
    okno_cfg.grab_set()
    okno_cfg.focus_force()

# --- INICJALIZACJA GŁÓWNEGO OKNA CUSTOMTKINTER + DND ---
ctk.set_appearance_mode("dark" if zapisane_ustawienia["ciemny"] else "light")
ctk.set_default_color_theme("blue")

try:
    ctk.CTkToplevel._windows_set_titlebar_icon = lambda self: ustaw_ikone_okna(self)
except Exception:
    pass

class CdaDownloaderApp(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        try:
            self.TkdndVersion = TkinterDnD._require(self)
            self.has_dnd = True
        except Exception:
            self.has_dnd = False

    def _windows_set_titlebar_icon(self):
        ustaw_ikone_okna(self)

okno = CdaDownloaderApp()
okno.title(f"Cda Universal Advanced Downloader v{__version__}")
okno.geometry("940x850")
okno.minsize(880, 750)
ustaw_ikone_okna(okno)

# --- NAGŁÓWEK ---
ramka_naglowek = ctk.CTkFrame(okno, fg_color="transparent")
ramka_naglowek.pack(fill="x", padx=16, pady=(10, 4))

ctk.CTkLabel(
    ramka_naglowek,
    text=f"Cda Universal Downloader v{__version__}",
    font=ctk.CTkFont(size=18, weight="bold")
).pack(side="left")

var_wierzch = tk.BooleanVar(value=zapisane_ustawienia["wierzch"])
ctk.CTkSwitch(
    ramka_naglowek,
    text="Na wierzchu",
    variable=var_wierzch,
    command=przelacz_zawsze_na_wierzchu,
    font=ctk.CTkFont(size=12, weight="bold")
).pack(side="right", padx=(12, 0))

var_ciemny = tk.BooleanVar(value=zapisane_ustawienia["ciemny"])
ctk.CTkSwitch(
    ramka_naglowek,
    text="Tryb ciemny",
    variable=var_ciemny,
    command=przelacz_tryb_ciemny,
    font=ctk.CTkFont(size=12, weight="bold")
).pack(side="right")

var_alt_klik = tk.BooleanVar(value=zapisane_ustawienia.get("alt_klik", False))
sw_alt_klik = ctk.CTkSwitch(
    ramka_naglowek,
    text=formatuj_etykiete_przechwytywania(
        _przechwytywanie_cfg["modyfikatory"],
        _przechwytywanie_cfg["przycisk"],
        krotka=False
    ),
    variable=var_alt_klik,
    command=przelacz_alt_klik,
    font=ctk.CTkFont(size=12, weight="bold")
)
sw_alt_klik.pack(side="right", padx=(0, 14))

btn_ustawienia_alt_klik = ctk.CTkButton(
    ramka_naglowek,
    text="⚙",
    width=28,
    height=24,
    corner_radius=6,
    fg_color=("gray78", "#343638"),
    hover_color=("gray68", "#484b4e"),
    text_color=("#1a1a1a", "#DCE4EE"),
    font=ctk.CTkFont(size=14, weight="bold"),
    command=otworz_ustawienia_przechwytywania
)
btn_ustawienia_alt_klik.pack(side="right", padx=(0, 6))

# --- KARTA 1: LINKI I PODGLĄD ---
karta_linki = ctk.CTkFrame(okno, corner_radius=12)
karta_linki.pack(fill="x", padx=16, pady=5)

gora_linkow = ctk.CTkFrame(karta_linki, fg_color="transparent")
gora_linkow.pack(fill="x", padx=14, pady=(8, 4))

ctk.CTkLabel(
    gora_linkow,
    text="Wklej linki lub kod <iframe> (CDA, YouTube, VK Video, Mega.nz, OK.ru, playlisty):",
    font=ctk.CTkFont(size=13, weight="bold")
).pack(side="left")

ctk.CTkButton(gora_linkow, text="Wyczyść", width=75, height=26, fg_color=("#757575", "#424242"), command=wyczysc_linki).pack(side="right", padx=(6, 0))
ctk.CTkButton(gora_linkow, text="Wklej", width=75, height=26, command=wklej_link).pack(side="right")

pole_linkow = ctk.CTkTextbox(karta_linki, height=62, font=ctk.CTkFont(size=12), corner_radius=8)
pole_linkow.pack(fill="x", padx=14, pady=(2, 8))
pole_linkow.bind("<KeyRelease>", lambda e: zaplanuj_podglad_linku(e, normalizuj=False))
pole_linkow.bind("<<Paste>>", lambda e: okno.after(30, lambda: zaplanuj_podglad_linku(normalizuj=True)))
if okno.has_dnd:
    try:
        pole_linkow._textbox.drop_target_register(DND_TEXT)
        pole_linkow._textbox.dnd_bind('<<Drop>>', obsluga_drop)
    except Exception:
        pass

# Karta podglądu miniatury i jakości
ramka_podgladu = ctk.CTkFrame(karta_linki, corner_radius=8)
ramka_podgladu.pack(fill="x", padx=14, pady=(0, 10))

lbl_podglad_miniatura = ctk.CTkLabel(
    ramka_podgladu,
    text="Brak\nminiatury",
    width=128,
    height=72,
    fg_color=("gray82", "gray20"),
    corner_radius=6,
    font=ctk.CTkFont(size=11)
)
lbl_podglad_miniatura.pack(side="left", padx=8, pady=8)

ramka_podglad_tekst = ctk.CTkFrame(ramka_podgladu, fg_color="transparent")
ramka_podglad_tekst.pack(side="left", fill="both", expand=True, padx=(4, 10), pady=8)

lbl_podglad_tytul = ctk.CTkLabel(
    ramka_podglad_tekst,
    text="Wklej link lub kod <iframe> powyżej, aby zobaczyć tytuł, miniaturę i dostępne jakości.",
    font=ctk.CTkFont(size=12, weight="bold"),
    anchor="w"
)
lbl_podglad_tytul.pack(fill="x")

lbl_podglad_szczegoly = ctk.CTkLabel(
    ramka_podglad_tekst,
    text="",
    font=ctk.CTkFont(size=11),
    text_color=("gray35", "gray70"),
    anchor="w"
)
lbl_podglad_szczegoly.pack(fill="x", pady=(2, 4))

ramka_chipow_jakosci = ctk.CTkFrame(ramka_podglad_tekst, fg_color="transparent", height=24)
ramka_chipow_jakosci.pack(fill="x")

# --- KARTA 2: USTAWIENIA POBIERANIA I ZAPISU ---
karta_opcje = ctk.CTkFrame(okno, corner_radius=12)
karta_opcje.pack(fill="x", padx=16, pady=5)

siatka_opcji = ctk.CTkFrame(karta_opcje, fg_color="transparent")
siatka_opcji.pack(fill="x", padx=14, pady=(10, 4))
siatka_opcji.grid_columnconfigure(1, weight=1)
siatka_opcji.grid_columnconfigure(2, weight=2)

ctk.CTkLabel(siatka_opcji, text="Format:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=0, column=0, sticky="w", pady=4)
opcje_formatu = ["Wideo + Audio (MP4)", "Tylko Audio (MP3)", "Tylko Wideo (bez dźwięku)"]
combo_format = ctk.CTkComboBox(siatka_opcji, values=opcje_formatu, state="readonly", width=210, command=zapisz_ustawienia)
combo_format.set(zapisane_ustawienia["format"] if zapisane_ustawienia["format"] in opcje_formatu else opcje_formatu[0])
combo_format.grid(row=0, column=1, sticky="w", padx=(8, 16), pady=4)

ramka_limit = ctk.CTkFrame(siatka_opcji, fg_color="transparent")
ramka_limit.grid(row=0, column=2, sticky="w", pady=4)
ctk.CTkLabel(ramka_limit, text="Maksymalnie naraz:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left")
opcje_limitu = ["1", "2", "3", "4", "5"]
combo_limit = ctk.CTkComboBox(ramka_limit, values=opcje_limitu, state="readonly", width=75, command=zapisz_ustawienia)
combo_limit.set(str(zapisane_ustawienia["limit"]) if str(zapisane_ustawienia["limit"]) in opcje_limitu else "3")
combo_limit.pack(side="left", padx=(8, 0))

var_opoznienie_aktywne = tk.BooleanVar(value=bool(zapisane_ustawienia.get("opoznienie_aktywne", False)))
chk_opoznienie = ctk.CTkCheckBox(
    ramka_limit,
    text="Odstęp (s):",
    variable=var_opoznienie_aktywne,
    font=ctk.CTkFont(size=12, weight="bold"),
    command=przelacz_opoznienie
)
chk_opoznienie.pack(side="left", padx=(14, 6))

var_opoznienie_sekundy = tk.StringVar(value=str(zapisane_ustawienia.get("opoznienie_sekundy", "1.0")))
var_opoznienie_sekundy.trace_add("write", on_opoznienie_zmiana)
vcmd_opoznienie = (okno.register(tylko_liczba_dziesietna), '%P')
entry_opoznienie = ctk.CTkEntry(
    ramka_limit,
    textvariable=var_opoznienie_sekundy,
    width=58,
    height=28,
    justify="center",
    font=ctk.CTkFont(size=12, weight="bold"),
    validate="key",
    validatecommand=vcmd_opoznienie
)
entry_opoznienie.pack(side="left")

ctk.CTkLabel(siatka_opcji, text="Jakość wideo:", font=ctk.CTkFont(size=12, weight="bold")).grid(row=1, column=0, sticky="w", pady=4)
opcje_jakosci = ["Najlepsza dostępna", "2160p", "1440p", "1080p", "720p", "480p", "360p", "240p", "144p"]
combo_jakosc = ctk.CTkComboBox(siatka_opcji, values=opcje_jakosci, state="readonly", width=210, command=zapisz_ustawienia)
combo_jakosc.set(zapisane_ustawienia["jakosc"] if zapisane_ustawienia["jakosc"] in opcje_jakosci else opcje_jakosci[0])
combo_jakosc.grid(row=1, column=1, sticky="w", padx=(8, 16), pady=4)

ramka_analog_burn = ctk.CTkFrame(siatka_opcji, fg_color="transparent")
ramka_analog_burn.grid(row=1, column=2, sticky="w", pady=4)

var_retro = tk.BooleanVar(value=zapisane_ustawienia["retro"])
chk_analog_mode = ctk.CTkCheckBox(
    ramka_analog_burn,
    text="Analog Mode Old",
    variable=var_retro,
    font=ctk.CTkFont(size=12, weight="bold"),
    command=przelacz_analog_mode
)
chk_analog_mode.pack(side="left", padx=(0, 12))

var_burn_subs = tk.BooleanVar(value=zapisane_ustawienia["burn_subs"])
chk_burn_subs = ctk.CTkCheckBox(
    ramka_analog_burn,
    text="Wypal napisy na stałe (.mp4)",
    variable=var_burn_subs,
    font=ctk.CTkFont(size=12),
    command=zapisz_ustawienia
)
chk_burn_subs.pack(side="left")

ctk.CTkLabel(siatka_opcji, text="Napisy (YT / inne):", font=ctk.CTkFont(size=12, weight="bold")).grid(row=2, column=0, sticky="w", pady=4)
opcje_napisow = ["Brak", "Polski (pl)", "Angielski (en)", "Polski + Angielski (pl, en)", "Wybierz z listy..."]
combo_napisy = ctk.CTkComboBox(siatka_opcji, values=opcje_napisow, state="readonly", width=210, command=zapisz_ustawienia)
combo_napisy.set(zapisane_ustawienia["napisy_tryb"] if zapisane_ustawienia["napisy_tryb"] in opcje_napisow else "Brak")
combo_napisy.grid(row=2, column=1, sticky="w", padx=(8, 16), pady=4)

ramka_ogladajanime = ctk.CTkFrame(siatka_opcji, fg_color="transparent")
ramka_ogladajanime.grid(row=2, column=2, sticky="w", pady=4)

var_ogladajanime = tk.BooleanVar(value=zapisane_ustawienia["ogladajanime"])
chk_ogladajanime = ctk.CTkCheckBox(
    ramka_ogladajanime,
    text="ogladajanime mode",
    variable=var_ogladajanime,
    font=ctk.CTkFont(size=12, weight="bold"),
    command=przelacz_ogladajanime_mode
)
chk_ogladajanime.pack(side="left", padx=(0, 10))

var_zachowaj_oryginal = tk.BooleanVar(
    value=bool(zapisane_ustawienia["ogladajanime"] and zapisane_ustawienia.get("zachowaj_oryginal", False))
)
chk_zachowaj_oryginal = ctk.CTkCheckBox(
    ramka_ogladajanime,
    text="Zachowaj oryginał",
    variable=var_zachowaj_oryginal,
    font=ctk.CTkFont(size=12),
    command=przelacz_zachowaj_oryginal
)
chk_zachowaj_oryginal.pack(side="left", padx=(0, 10))

btn_konwertuj = ctk.CTkButton(
    ramka_ogladajanime,
    text="Konwertuj",
    width=95,
    height=26,
    fg_color=("#2b7de9", "#1f538d"),
    font=ctk.CTkFont(size=12, weight="bold"),
    command=konwertuj_lokalny_film
)
btn_konwertuj.pack(side="left")

# Sekcja "Zapisz jako:"
ramka_nazwy = ctk.CTkFrame(karta_opcje, fg_color="transparent")
ramka_nazwy.pack(fill="x", padx=14, pady=(4, 6))

var_wlasna_nazwa = tk.BooleanVar(value=zapisane_ustawienia["wlasna_nazwa"])
ctk.CTkCheckBox(
    ramka_nazwy,
    text="Zapisz jako:",
    variable=var_wlasna_nazwa,
    font=ctk.CTkFont(size=12, weight="bold"),
    command=przelacz_wlasna_nazwe
).pack(side="left")

var_szablon_nazwy = tk.StringVar(value=zapisane_ustawienia["szablon_nazwy"])
var_szablon_nazwy.trace_add("write", zapisz_ustawienia)
pole_wlasnej_nazwy = ctk.CTkEntry(ramka_nazwy, textvariable=var_szablon_nazwy, height=28)
pole_wlasnej_nazwy.pack(side="left", fill="x", expand=True, padx=(8, 6))

btn_wybierz_plik_nazwy = ctk.CTkButton(
    ramka_nazwy,
    text="Wybierz plik",
    width=92,
    height=28,
    fg_color=("#2b7de9", "#1f538d"),
    font=ctk.CTkFont(size=11, weight="bold"),
    command=wybierz_plik_do_nazwy
)
btn_wybierz_plik_nazwy.pack(side="left", padx=(0, 10))

lbl_licznik_n = ctk.CTkLabel(ramka_nazwy, text="%N%:", font=ctk.CTkFont(size=12, weight="bold"))
lbl_licznik_n.pack(side="left")

ramka_licznik_kontener = ctk.CTkFrame(ramka_nazwy, fg_color="transparent")
ramka_licznik_kontener.pack(side="left", padx=(4, 6))

ramka_licznik_pm = ctk.CTkFrame(ramka_licznik_kontener, fg_color="transparent")
ramka_licznik_pm.pack(fill="x", pady=(0, 2))

btn_licznik_plus = ctk.CTkButton(
    ramka_licznik_pm,
    text="+",
    width=24,
    height=16,
    corner_radius=4,
    font=ctk.CTkFont(size=12, weight="bold"),
    fg_color=("#2b7de9", "#1f538d"),
    command=lambda: zmien_licznik_o(1)
)
btn_licznik_plus.pack(side="left")

btn_licznik_minus = ctk.CTkButton(
    ramka_licznik_pm,
    text="-",
    width=24,
    height=16,
    corner_radius=4,
    font=ctk.CTkFont(size=12, weight="bold"),
    fg_color=("#757575", "#424242"),
    command=lambda: zmien_licznik_o(-1)
)
btn_licznik_minus.pack(side="right")

var_licznik_input = tk.StringVar(value=formatuj_numer_licznika(licznik_filmow, licznik_szerokosc))
var_licznik_input.trace_add("write", on_licznik_zmiana)
vcmd_cyfry = (okno.register(tylko_cyfry), '%P')
entry_licznik = ctk.CTkEntry(
    ramka_licznik_kontener,
    textvariable=var_licznik_input,
    width=54,
    height=26,
    justify="center",
    font=ctk.CTkFont(size=12, weight="bold"),
    validate="key",
    validatecommand=vcmd_cyfry
)
entry_licznik.pack(fill="x")
entry_licznik.bind("<FocusOut>", on_licznik_focus_out)
entry_licznik.bind("<Return>", lambda e: okno.focus())

btn_reset_licznik = ctk.CTkButton(ramka_nazwy, text="Resetuj", width=65, height=28, fg_color=("#757575", "#424242"), command=resetuj_licznik)
btn_reset_licznik.pack(side="left")

# Sekcja Folder zapisu (nr.1 = Downloads bez możliwości usunięcia, tylko włącz/wyłącz; łącznie 1 do max 10)
foldery_zapisu = normalizuj_liste_folderow(
    zapisane_ustawienia.get("katalogi_zapisu"),
    domyslny_katalog=pobierz_folder_downloads()
)
downloads_aktywny = bool(zapisane_ustawienia.get("downloads_aktywny", True))
if len(foldery_zapisu) <= 1:
    downloads_aktywny = True
aktywny_folder_idx = max(0, min(len(foldery_zapisu) - 1, int(zapisane_ustawienia.get("aktywny_katalog_idx", 0))))
if aktywny_folder_idx == 0 and not downloads_aktywny:
    aktywny_folder_idx = 1 if len(foldery_zapisu) > 1 else 0

ramka_sciezki = ctk.CTkFrame(karta_opcje, fg_color="transparent")
ramka_sciezki.pack(fill="x", padx=14, pady=(2, 8))

lbl_folder_zapisu = ctk.CTkLabel(
    ramka_sciezki,
    text=f"Folder zapisu ({len(foldery_zapisu)}/{MAKS_FOLDEROW_ZAPISU}):",
    font=ctk.CTkFont(size=12, weight="bold")
)
lbl_folder_zapisu.pack(side="left")

_poczatkowe_etykiety = [
    formatuj_etykiete_folderu_zapisu(i, p, downloads_aktywny=downloads_aktywny)
    for i, p in enumerate(foldery_zapisu)
]
var_wybrany_folder_etykieta = tk.StringVar(value=_poczatkowe_etykiety[aktywny_folder_idx])
combo_foldery_zapisu = ctk.CTkOptionMenu(
    ramka_sciezki,
    variable=var_wybrany_folder_etykieta,
    values=_poczatkowe_etykiety,
    width=148,
    height=28,
    font=ctk.CTkFont(size=11, weight="bold"),
    command=zmien_aktywny_folder_z_listy
)
combo_foldery_zapisu.pack(side="left", padx=(6, 6))

sciezka_zapisu = tk.StringVar(value=foldery_zapisu[aktywny_folder_idx])
pole_sciezki = ctk.CTkEntry(ramka_sciezki, textvariable=sciezka_zapisu, state="readonly", height=28)
pole_sciezki.pack(side="left", fill="x", expand=True, padx=(0, 6))

btn_toggle_downloads = ctk.CTkButton(
    ramka_sciezki,
    text="Wył. nr.1",
    width=62,
    height=28,
    fg_color=("#757575", "#424242"),
    hover_color=("#616161", "#303030"),
    font=ctk.CTkFont(size=11, weight="bold"),
    command=przelacz_downloads_aktywny
)
btn_toggle_downloads.pack(side="left", padx=(0, 4))

btn_dodaj_folder = ctk.CTkButton(
    ramka_sciezki,
    text="+ Dodaj",
    width=62,
    height=28,
    fg_color="#2e7d32",
    hover_color="#1b5e20",
    font=ctk.CTkFont(size=11, weight="bold"),
    command=dodaj_folder_zapisu
)
btn_dodaj_folder.pack(side="left", padx=(0, 4))

btn_usun_folder = ctk.CTkButton(
    ramka_sciezki,
    text="−",
    width=28,
    height=28,
    fg_color=("#c62828", "#b71c1c"),
    hover_color=("#8e0000", "#7f0000"),
    font=ctk.CTkFont(size=14, weight="bold"),
    command=usun_folder_zapisu
)
btn_usun_folder.pack(side="left", padx=(0, 4))

btn_zmien_folder = ctk.CTkButton(ramka_sciezki, text="Zmień", width=58, height=28, command=wybierz_folder)
btn_zmien_folder.pack(side="left", padx=(0, 4))
ctk.CTkButton(ramka_sciezki, text="Otwórz", width=58, height=28, fg_color=("#757575", "#424242"), command=otworz_folder).pack(side="left")

przycisk_pobierz = ctk.CTkButton(
    karta_opcje,
    text="+ Dodaj do kolejki",
    font=ctk.CTkFont(size=14, weight="bold"),
    fg_color="#2e7d32",
    hover_color="#1b5e20",
    height=36,
    command=dodaj_do_kolejki
)
przycisk_pobierz.pack(fill="x", padx=14, pady=(0, 10))

# --- KARTA 3: INTERAKTYWNA KOLEJKA ZADAŃ ---
karta_kolejka = ctk.CTkFrame(okno, corner_radius=12)
karta_kolejka.pack(fill="both", expand=True, padx=16, pady=(5, 12))

naglowek_kolejki = ctk.CTkFrame(karta_kolejka, fg_color="transparent")
naglowek_kolejki.pack(fill="x", padx=14, pady=(8, 4))

status_ogolny = ctk.CTkLabel(
    naglowek_kolejki,
    text="Gotowe do pracy • Brak aktywnych zadań",
    font=ctk.CTkFont(size=13, weight="bold"),
    text_color=("#2e7d32", "#66bb6a")
)
status_ogolny.pack(side="left")

ramka_akcje_kolejki = ctk.CTkFrame(naglowek_kolejki, fg_color="transparent")
ramka_akcje_kolejki.pack(side="right")

btn_wyczysc_zakonczone = ctk.CTkButton(
    ramka_akcje_kolejki,
    text="Wyczyść zakończone",
    width=135,
    height=26,
    fg_color=("#757575", "#424242"),
    font=ctk.CTkFont(size=11, weight="bold"),
    command=wyczysc_zakonczone_zadania
)
btn_wyczysc_zakonczone.pack(side="right")

btn_ponow_bledne = ctk.CTkButton(
    ramka_akcje_kolejki,
    text="↻ Ponów wszystkie",
    width=155,
    height=26,
    fg_color=("#1565c0", "#1976d2"),
    hover_color=("#0d47a1", "#1565c0"),
    font=ctk.CTkFont(size=11, weight="bold"),
    command=ponow_wszystkie_bledne
)

lista_kolejki_scroll = ctk.CTkScrollableFrame(karta_kolejka, corner_radius=8)
lista_kolejki_scroll.pack(fill="both", expand=True, padx=12, pady=(4, 10))

wyczysc_stare_katalogi_temp()
odswiez_kontrolki_folderow_zapisu()
aktualizuj_wyglad_sekcji_nazwy()
aktualizuj_wyglad_opcji_wideo()
aktualizuj_wyglad_opoznienia()
przelacz_zawsze_na_wierzchu()
if bool(var_alt_klik.get()) and os.name == 'nt':
    _uruchom_lub_zatrzymaj_alt_klik(True)
inicjalizacja_zakonczona = True
zapisz_ustawienia(natychmiast=True)

def przy_zamknieciu():
    _uruchom_lub_zatrzymaj_alt_klik(False)
    zapisz_ustawienia(natychmiast=True)
    try:
        okno.destroy()
    except Exception:
        pass
    os._exit(0)

okno.protocol("WM_DELETE_WINDOW", przy_zamknieciu)
okno.after(250, aktualizuj_gui)

threading.Thread(target=sprawdz_i_utworz_skrot_start_menu, daemon=True).start()
threading.Thread(target=zarzadca_kolejki, daemon=True).start()

okno.mainloop()