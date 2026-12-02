"""Map packaged extra models to playable families and parse the two NST shop menus."""
import re

FAMILIES = {
    'm4a1': 'acrb hk416 scar xm8 xm8xm320 m4a1_m203',
    'ak47': 'ak47black ak47laucher cv47 golden_ak47',
    'galil': 'fnc k1a k1ases',
    'aug': 'l85 l85a2',
    'deagle': 'anaconda infinitysb infinitysr infinityss m79',
    'elite': 'ddeagle infinity infinityex1',
    'ump45': 'kriss thompson_gold',
    'mp5navy': 'dmp7a1 mp7a1 mp7a160r mp5_m203',
    'awp': 'awpns aw50 awp_xmas r93 trg42',
    'scout': 'nagant',
    'g3sg1': 'svd svdex sl8 vsk94',
    'm249': 'hk23 m134 m134_xmas m249_xmas m249ex mg3 mg3_xmas qbb95 qbb95ex',
    'm3': 'spas dbarrel m1887 m1887g',
    'xm1014': 'usas usas12camo',
    'knife': 'axe combatknife hdagger jknife hammer',
    'hegrenade': 'cake fgrenade2 heartbomb m24grenade mooncake pumpkin grenade_fire grenade_infect zombibomb',
    'flashbang': 'grenade_frost',
    'smokegrenade': 'grenade_flare',
}

NAMES = dict(mp5_m203='MP5 + M203',dmp7a1='双持 MP7A1', ddeagle='双持沙漠之鹰', nagant='MOSIN-NAGANT M28/30',
             ak47laucher='AK47-Laucher', svdex='SVDEX-Laucher', k1ases='K1A SES',
             golden_ak47='Golden AK47', m4a1_m203='M4A1 + M203', zombibomb='僵尸手雷', awpns='AWP-NS', spas='SPAS', grenade_fire='燃烧手雷',
             grenade_frost='冰冻手雷', grenade_infect='感染手雷', grenade_flare='照明手雷',
             axe='暴龙魔爪', combatknife='灭灵军刺', hdagger='兽王铜匕', jknife='星芒蝶翼',
             hammer='铁锤', cake='蛋糕手雷', fgrenade2='破片高爆雷', heartbomb='心形手雷',
             m24grenade='M24 柄式手雷', mooncake='雷陷月饼', pumpkin='南瓜手雷')
MODEL_ROOTS = {'mp5_m203':'','nagant':'csws/whitedeath','m4a1_m203':'','spas':'','awpns':'','zombibomb':'nst_zombie'}
for name in ('golden_ak47','grenade_fire','grenade_flare','grenade_frost','grenade_infect'):
    MODEL_ROOTS[name] = 'zombie_plague'


def menu_entries(paths):
    result = {}
    for path in sorted(paths):
        widgets = {}
        for block in re.findall(r'\{([^{}]+)\}',path.read_text(encoding='utf-8-sig',errors='replace')):
            fields = {k.lower():v for k,v in re.findall(r'"([^"]+)"\s*"([^"]*)"',block)}
            widgets[fields.get('fieldname','')] = fields
        for field, widget in widgets.items():
            cmd = widget.get('command','').split()
            if len(cmd) != 2 or cmd[0] != 'nst_buy_wpn':
                continue
            label = widgets.get(field.replace('-bottom','-name'),{}).get('labeltext','')
            match = re.fullmatch(r'(.+?)\s*-\s*\$?([0-9]+)\$?\s*',label)
            if match:
                result[cmd[1]] = (match[1].strip(),int(match[2]),path)
    return result


def extend(weapons, base, root, config, rows):
    menus = menu_entries((root/'resource/UI').glob('NSTWpn_*.res'))
    launchers = {row['model']:row for row in rows(config/'nst_wpn_l.ini','utf-8-sig')}
    zp = dict(re.findall(r'^zp_(\w+)\s+([.0-9]+)', (config/'zombieplague.cfg').read_text(encoding='utf-8-sig',errors='replace'),re.M))
    for family, ids in FAMILIES.items():
        for key in ids.split():
            shared = base[family]
            menu = menus.get(key)
            name = menu[0] if menu else NAMES.get(key,key.replace('_',' ').upper())
            price = menu[1] if menu else shared['price'] or 1000
            origin = str(menu[2].relative_to(root.parent)) if menu else '同类物品重建价'
            clip, reserve = shared['clip'],shared['reserve']
            card = root/'classes'/(key+'.res')
            if not card.exists():
                card = root/'classes'/(key.upper()+'.res')
            if card.exists():
                content = card.read_text(encoding='utf-8-sig',errors='replace')
                ammo = re.search(r'"labelText"\s*":\s*(\d+)\s*/\s*(\d+)"',content,re.I)
                if ammo:
                    clip,reserve = map(int,ammo.groups())
                card_price = re.search(r'"labelText"\s*":\s*\$(\d+)"',content,re.I)
                if card_price and not menu:
                    price = int(card_price[1])
                    origin = str(card.relative_to(root.parent))
            entry = dict(shared,id=key,name=name,buyable=True,team='both',price=price,first_stage=7,
                         clip=clip,reserve=reserve,price_source=origin,model_root=MODEL_ROOTS.get(key,'nst_wpn'))
            if key in ('m4a1_m203','spas','awpns'):
                entry['model_id'] = family
            if key=='mp5_m203':
                entry.update(model_id='mp5', launcher=dict(nade=5,radius=200,nade_dmg=75,time_r=1,time_c=1))
            if key=='awpns': entry.update(price=4500,price_source='cstrike/resource/UI/BuyRifles_CT.res')
            if key=='nagant': entry.update(clip=5,price=3700,price_source='cstrike/classes/nagant.res')
            if key=='zombibomb': entry.update(infected_only=True,first_stage=8)
            if key in launchers:
                row = launchers[key]
                entry.update(launcher=row,price=int(row['cost']),price_source=str((config/'nst_wpn_l.ini').relative_to(root.parent)),
                             clip=int(row['clip']),reserve=int(row['ammo']),
                             damage=round(shared['damage']*float(row['damage'])),interval=shared['interval']*float(row['speed']))
            if key=='m79':
                entry.update(clip=1,reserve=int(row['nade'])-1,ammo_type='40mm',interval=float(row['time_r']))
            if key in ('xm8xm320','m4a1_m203'):
                entry['launcher'] = dict(nade=5,radius=200,nade_dmg=150,time_c=1)
            if key=='grenade_fire':
                entry.update(duration=float(zp['fire_duration']),tick_damage=int(zp['fire_damage']),slowdown=float(zp['fire_slowdown']))
            if key=='grenade_frost': entry['duration'] = float(zp['frost_duration'])
            if key=='grenade_flare': entry.update(duration=float(zp['flare_duration']),light_size=float(zp['flare_size']))
            weapons[key] = entry
