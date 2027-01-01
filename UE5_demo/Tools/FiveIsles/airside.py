"""Falcon Sound metre stations shared by the yard, buildings and survey.
The runway and apron use the flight line axis, quarters use district north.
"""
from math import pi

HANGARS=(-468.,-342.,-241.,-153.,-63.,36.)
TOWER=(156.,256.)
HELIPADS=((329.,164.),(340.,260.))
EXITS=(-812.,-450.,0.,430.,812.)
HALLS=((-29.,77.,pi/2,12.,10.,3.8),(41.,83.,-pi/2,20.,12.,4.25),
       (74.,37.,-.104,26.,14.,3.96),(-58.,-49.,pi*.67,23.,17.,4.52),
       (53.,-33.,pi,18.,16.,4.28),(-84.,48.,.14,31.,22.,7.11))
def dimensions(wide):
    return (64.,52.,15.3) if wide else (38.,31.,8.1)

