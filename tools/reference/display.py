import ctypes
import os
import time
from PIL import ImageGrab


def click(x, y):
    x11 = ctypes.CDLL("libX11.so.6")
    xtest = ctypes.CDLL("libXtst.so.6")
    ptr = ctypes.c_void_p
    x11.XOpenDisplay.restype = ptr
    display = x11.XOpenDisplay(None)
    xtest.XTestFakeMotionEvent.argtypes = [ptr, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_ulong]
    xtest.XTestFakeButtonEvent.argtypes = [ptr, ctypes.c_uint, ctypes.c_int, ctypes.c_ulong]
    x11.XFlush.argtypes = [ptr]
    x11.XCloseDisplay.argtypes = [ptr]
    xtest.XTestFakeMotionEvent(display, -1, x, y, 0)
    xtest.XTestFakeButtonEvent(display, 1, 1, 0)
    x11.XFlush(display)
    time.sleep(.1)
    xtest.XTestFakeButtonEvent(display, 1, 0, 0)
    x11.XFlush(display)
    x11.XCloseDisplay(display)


def key(keysym):
    x11 = ctypes.CDLL("libX11.so.6")
    xtest = ctypes.CDLL("libXtst.so.6")
    ptr = ctypes.c_void_p
    x11.XOpenDisplay.restype = ptr
    display = x11.XOpenDisplay(None)
    x11.XKeysymToKeycode.argtypes = [ptr,ctypes.c_ulong]
    key = x11.XKeysymToKeycode(display,keysym)
    xtest.XTestFakeKeyEvent.argtypes = [ptr,ctypes.c_uint,ctypes.c_int,ctypes.c_ulong]
    x11.XFlush.argtypes = [ptr]
    x11.XCloseDisplay.argtypes = [ptr]
    xtest.XTestFakeKeyEvent(display,key,1,0)
    x11.XFlush(display)
    time.sleep(.12)
    xtest.XTestFakeKeyEvent(display,key,0,0)
    x11.XFlush(display)
    x11.XCloseDisplay(display)


def grab():
    screen=ImageGrab.grab(xdisplay=os.environ["DISPLAY"])
    return screen
