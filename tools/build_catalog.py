#!/usr/bin/env python3
"""Build offline Godot catalog from the adjacent read-only GoldSrc tree."""
import argparse
import configparser
import io
import json
import re
import shutil
import struct
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image
from build_assets import ASSET_ROOT, GAME_ROOT, PROJECT_ROOT, sha256
from mdl_to_gltf import Studio
from extended_weapons import extend

MODELS = GAME_ROOT / 'cstrike/models'
SOUNDS = GAME_ROOT / 'cstrike/sound'
CFG = GAME_ROOT / 'cstrike/addons/amxmodx/configs'
OUT = ASSET_ROOT / 'catalog'
MANIFEST = ASSET_ROOT / 'catalog_sources.json'
# CS weapon ID, HUD ID, display name, category, team, cost, clip, reserve,
# per-projectile base damage, interval, fire sample. Times are gameplay defaults.
NATIVE = """
17 glock18 Glock_18 pistol both 400 20 120 25 .15 glock18-2
16 usp USP pistol both 500 12 100 34 .15 usp_unsil-1
1 p228 P228 pistol both 600 13 52 32 .15 p228-1
26 deagle Desert_Eagle pistol both 650 7 35 54 .225 deagle-1
11 fiveseven Five-SeveN pistol CT 750 20 100 20 .15 fiveseven-1
10 elite Dual_Elites pistol T 800 30 120 36 .122 elite_fire
23 tmp TMP smg CT 1250 30 120 20 .07 tmp-1
7 mac10 MAC-10 smg T 1400 30 100 29 .075 mac10-1
19 mp5navy MP5 smg both 1500 30 120 26 .075 mp5-1
12 ump45 UMP45 smg both 1700 25 100 30 .10 ump45-1
30 p90 P90 smg both 2350 50 100 21 .066 p90-1
21 m3 M3 shotgun both 1700 8 32 20 .875 m3-1
5 xm1014 XM1014 shotgun both 3000 7 32 20 .25 xm1014-1
14 galil Galil rifle T 2000 35 90 30 .0875 galil-1
15 famas FAMAS rifle CT 2250 25 90 30 .0825 famas-1
28 ak47 AK-47 rifle T 2500 30 90 36 .10 ak47-1
22 m4a1 M4A1 rifle CT 3100 30 90 32 .0875 m4a1_unsil-1
8 aug AUG rifle CT 3500 30 90 32 .0825 aug-1
27 sg552 SG552 rifle T 3500 30 90 33 .0825 sg552-1
3 scout Scout sniper both 2750 10 90 75 1.25 scout_fire-1
18 awp AWP sniper both 4750 10 30 115 1.45 awp1
24 g3sg1 G3SG1 sniper T 5000 20 90 80 .25 g3sg1-1
13 sg550 SG550 sniper CT 4200 30 90 70 .25 sg550-1
20 m249 M249 machinegun both 5750 100 200 32 .08 m249-1
29 knife 默认刀 melee both 0 0 0 25 .4 knife_slash1
4 hegrenade 高爆手雷 grenade both 300 1 0 100 1.0 hegrenade-1
25 flashbang 闪光弹 grenade both 200 1 0 0 1.0 flashbang-1
9 smokegrenade 烟雾弹 grenade both 300 1 0 0 1.0 sg_explode
6 c4 C4 objective T 0 1 0 0 1.0 c4_plant
"""
BASE = {}
WEAPON_IDS = {}
# Values in GoldSrc units. NST [gravity] holds the weapon's movement speed.
SPEED = dict(scout=260,p90=245,m3=230,xm1014=240,galil=240,famas=240,
             ak47=221,m4a1=230,aug=240,sg552=235,awp=210,g3sg1=210,sg550=210,m249=220)
AMMO = {weapon:ammo for ammo,weapons in {
    '9mm':'glock18 elite tmp mp5navy', '45acp':'usp mac10 ump45',
    '357SIG':'p228','50AE':'deagle','57mm':'fiveseven p90','buckshot':'m3 xm1014',
    '556Nato':'galil famas m4a1 aug sg552 sg550', '762Nato':'ak47 scout g3sg1',
    '338Magnum':'awp','556NatoBox':'m249',
}.items() for weapon in weapons.split()}
for line in NATIVE.strip().splitlines():
    number, key, name, cat, team, price, clip, reserve, damage, interval, sample = line.split()
    slot = {'pistol': 'secondary', 'melee': 'melee', 'grenade': 'grenade', 'objective': 'objective'}.get(cat, 'primary')
    BASE[key] = dict(id=key, name=name.replace('_', ' '), category=cat, slot=slot, team=team,
                     price=int(price), clip=int(clip), reserve=int(reserve), damage=int(damage),
                     interval=float(interval), sample=sample, base=key, buyable=key not in ('c4', 'knife'),
                     speed_units=SPEED.get(key,250), ammo_type=AMMO.get(key,''))
    WEAPON_IDS[number] = key


def rows(path, encoding):
    return [dict(re.findall(r'\[([^\]]+)\]([^\[]*)', line.strip()))
            for line in path.read_text(encoding=encoding).splitlines() if line.startswith('[')]


def load_weapons():
    weapons = {key: dict(entry) for key, entry in BASE.items()}
    for row in rows(CFG / 'nst_wpn.ini', 'utf-8-sig'):
        if row.get('buy') != '1':
            continue
        key = row['model']
        base = BASE[WEAPON_IDS[row['wchange']]]
        entry = dict(base, id=key, name=row['name'], team={'0': 'both','1': 'T','2': 'CT'}[row['team']],
                     price=int(row['cost']), clip=int(row.get('clip', base['clip'])),
                     reserve=int(row.get('ammo', base['reserve'])), damage=round(base['damage'] * float(row['damage'])),
                     interval=round(base['interval'] * float(row.get('speed',1)), 5), nst=row, buyable=True,
                     speed_units=int(row.get('gravity',base['speed_units'])))
        if key == 'dualkriss':
            entry['category'] = 'smg'
        if key in ('m24','awpcamo','trg42g','m400','m95','wa2000','sl8g'):
            entry['category'] = 'sniper'
        weapons[key] = entry
    extend(weapons, BASE, GAME_ROOT/"cstrike", CFG, rows)
    return weapons


def resource(path):
    return 'res://' + path.relative_to(PROJECT_ROOT).as_posix()


def source_key(path):
    return path.relative_to(GAME_ROOT).as_posix()


def sequence_info(model):
    count, start = model.read(164, 'ii')
    result = {}
    for index in range(count):
        entry = start + index*176
        name = model.name(entry,32)
        if name in result:
            continue
        fps, = model.read(entry+32, 'f')
        frames, = model.read(entry+56,'i')
        count_events, events = model.read(entry+48, 'ii')
        sounds = []
        for j in range(count_events):
            pos = events + j*76
            frame, code = model.read(pos,'ii')
            if code == 5004:
                sample = model.name(pos+12,64).replace('\\','/').lower()
                sounds.append((frame / fps, sample))
        result[name] = (round((frames-1)/fps,5), sounds)
    return result


def view_actions(names):
    def match(*patterns):
        for pattern in patterns:
            for name in names:
                if re.search(pattern, name, re.I):
                    return name
        return ''
    return {key: value for key,value in {
        'idle': match('^idle_unsil$', 'idle'),
        'shoot': match('^shoot1_unsil$', 'midslash1', 'shoot', '^throw$', 'pressbutton'),
        'reload': match('^reload.*_unsil$', '^insert$', 'reload','reroad'),
        'draw': match('^draw_unsil$', 'draw', 'deploy|depoly'),
        'secondary': match('attack_knife', '^stab$', '^add_silencer$', '^sight_begin$', 'change'),
        'shoot_alt': match('midslash2', 'shoot_right1', '^shoot2_unsil$', 'shoot_?2$'),
        'shoot_empty': match('shootlast_unsil', 'shoot_empty', 'shoot_leftlast'),
        'reload_start': match('start_reload'), 'reload_end': match('after_reload'),
        'throw': match('^throw$'), 'pullpin': match('pullpin'), 'plant': match('pressbutton'),
        'silenced_idle': match('^idle$') if 'add_silencer' in names and 'idle_unsil' in names else '',
        'silenced_shoot': match('^shoot1$') if 'idle_unsil' in names else '',
        'silenced_reload': match('^reloadD?$') if 'idle_unsil' in names else '',
        'silenced_draw': match('^draw$') if 'idle_unsil' in names else '',
        'unsilence': match('detach_silencer'), 'sight_end': match('sight_end'),
        'change': match('change','chane','move_grenade','move_carbine','silencer_add','silencer_detach'), 'launcher': match('^grenade_shoot$','^launcher$'), 'spin': match('fire_ready'), 'skill': match('^skill$'),
    }.items() if value}


class Builder:
    def __init__(self):
        self.records = {}
        self.inputs = set()
        self.jobs = []

    def register(self, path, dest, **params):
        self.inputs.add(path)
        self.records[resource(dest)] = dict(source=source_key(path), **params)
        return resource(dest)

    def model(self, path, folder, name, body=0, sequences=()):
        dest = OUT / folder / (name+'.glb')
        self.jobs.append((path, dest, body, tuple(sorted(set(sequences)))))
        params = dict(body=body, sequences=list(sorted(set(sequences))))
        with path.open('rb') as model:
            model.seek(180)
            texture_count, = struct.unpack('<i', model.read(4))
        if not texture_count:
            texture_path = path.with_name(path.stem + 'T.mdl')
            self.inputs.add(texture_path)
            params.update(texture_source=source_key(texture_path), texture_sha256=sha256(texture_path))
        return self.register(path, dest, **params)

    def audio(self, name):
        if not name:
            return ''
        path = SOUNDS / name
        if not path.is_file():
            path = GAME_ROOT/'valve/sound'/name
            if not path.is_file():
                return ''
        dest = OUT / 'sounds' / name
        if resource(dest) not in self.records:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if not dest.is_file() or sha256(dest) != sha256(path):
                shutil.copyfile(path, dest)
            self.register(path, dest)
        return resource(dest)

    def views(self, entry, path, label, alt_path=None):
        model = Studio(path)
        sequences = sequence_info(model)
        actions = view_actions(sequences)
        if entry.get('id') == 'glock18':
            actions['burst_shoot'] = actions['shoot']
            actions['shoot'] = 'shoot3'
        clips = set(actions.values())
        groups, start = model.read(204,'ii')
        hand_bodies = []
        for index in range(groups):
            group = start+index*76
            count, base = model.read(group+64,'ii')
            if model.name(group,64).lower() == 'hands' and count > 1:
                hand_bodies.append(base)
        if not hand_bodies and not alt_path:
            entry['hand_mapping'] = 'source uses one fixed hand'
        entry['view'] = {'0': self.model(path,'view',label+'_0',0,clips),
                         '1': self.model(alt_path or path,'view',label+'_1',0 if alt_path or not hand_bodies else hand_bodies[0],clips)}
        entry['animations'] = actions
        if entry.get('id')=='glock18':
            actions.pop('secondary',None)  # CS burst changes fire mode without a silencer animation.
        entry['animation_times'] = {name: sequences[name][0] for name in sorted(clips)}
        entry['events'] = {}
        for name in sorted(clips):
            events = []
            for time, sample in sequences[name][1]:
                sound = self.audio(sample)
                if sound:
                    events.append(dict(time=round(time,5),sound=sound))
            if events:
                entry['events'][name] = events

    def gun(self, entry):
        key, base = entry['id'], entry['base']
        modelid = 'mp5' if key == 'mp5navy' else key
        modelid = entry.get('model_id',modelid)
        root = MODELS / entry.get('model_root','nst_wpn' if 'nst' in entry else '')
        alt = MODELS / 'nst_wpn/v_knife_w.mdl' if key == 'knife' else None
        self.views(entry,root / f'v_{modelid}.mdl',key,alt)
        held = root / f'p_{modelid}.mdl'
        if not held.exists():
            held = MODELS / f'p_{base}.mdl'
        entry['held'] = self.model(held,'held',key)
        world = root / f'w_{modelid}.mdl'
        if not world.exists() and entry.get('model_root')=='zombie_plague':
            world = MODELS / f'w_{base}.mdl'
        entry['world'] = self.model(world,'world',key) if world.exists() else ''
        entry['droppable'] = entry['slot'] in ('primary','secondary','objective')
        entry['pellets'] = {'m3':9, 'xm1014':6}.get(base,1)
        nst = entry.get('nst',{})
        entry['automatic'] = bool(int(nst.get('auto',int(entry['category'] in ('smg','rifle','machinegun') or base in ('g3sg1','sg550','xm1014')))))
        entry['zoom'] = ([40,10] if base=='awp' else [40,15] if base in ('scout','sg550','g3sg1') else [55] if base in ('aug','sg552') else [])
        if nst:
            entry['zoom'] = ([40,10] if entry['category']=='sniper' else [55]) if int(nst.get('zoom',0)) else []
        entry['special'] = ('bayonet' if key=='ak47knife' else 'dual_mode' if nst.get('type')=='2' else
            'scope' if entry['zoom'] else 'silencer' if 'silenced_idle' in entry['animations'] else
            'burst' if key in ('glock18','famas') else 'shell_reload' if base in ('m3','xm1014') else
            'melee' if entry['slot']=='melee' else base if entry['slot'] in ('grenade','objective') else '')
        reload_clip = entry['animations'].get('reload','')
        entry['reload_time'] = float(nst.get('reload',0)) or entry['animation_times'].get(reload_clip,0)
        if entry['slot'] in ('primary','secondary') and not reload_clip:
            raise ValueError('Missing reload: '+key)
        sample = entry.pop('sample')
        if nst and nst.get('sound','0') != '0' and (SOUNDS / f'weapons/{key}_shoot1.wav').exists():
            sample = key+'_shoot1'
        if entry.get('first_stage') and (SOUNDS/f'weapons/{key}_shoot1.wav').is_file():
            sample = key+'_shoot1'
        if key=='nagant': sample = 'csws/whitedeath/nagant-1'
        if entry['slot']=='melee' and key!='knife' and (SOUNDS/f'weapons/{key}_miss.wav').is_file():
            sample = key+'_miss'
        if key=='cartfrag':
            sample = 'cartfrag'
        entry['sounds'] = {'shoot': self.audio('weapons/'+sample+'.wav')}
        if not entry['sounds']['shoot']:
            raise ValueError('Missing firing sample: '+key+' / '+sample)
        for action in ('draw','reload'):
            events = entry['events'].get(entry['animations'].get(action,''),[])
            entry['sounds'][action] = events[0]['sound'] if events else ''
        if entry['special']=='silencer':
            entry['sounds']['silenced_shoot'] = self.audio('weapons/'+('usp1' if base=='usp' else 'm4a1-1')+'.wav')
        if key=='ak47knife':
            entry['sounds']['secondary'] = self.audio('weapons/ak47knife_hitmiss.wav')
            entry['sounds']['hit'] = self.audio('weapons/ak47knife_hitplayer.wav')
            entry['sounds']['wall'] = self.audio('weapons/ak47knife_hitwall.wav')
        if entry['slot']=='melee':
            hits = [self.audio(f'weapons/{key}_hit{i}.wav') for i in range(1,5)]
            entry['sounds']['hit'] = [sample for sample in hits if sample]
            entry['sounds']['stab'] = self.audio(f'weapons/{key}_stab.wav')
            entry['sounds']['wall'] = self.audio(f"weapons/{key}_hitwall{'1' if key=='knife' else ''}.wav")
        if key=='c4':
            entry['sounds'].update({k:self.audio('weapons/'+v+'.wav') for k,v in
                                    dict(beep='c4_beep1',disarm='c4_disarm',disarmed='c4_disarmed',explode='c4_explode1').items()})
            entry['dropped'] = self.model(MODELS/'w_backpack.mdl','world','c4_backpack')
        if nst.get('type')=='2':
            other = {}
            self.views(other,root/f'v_{modelid}_2.mdl',key+'_alt')
            other['sounds'] = {'shoot':self.audio(f'weapons/{key}_shoot2.wav') or entry['sounds']['shoot']}
            for action in ('draw','reload'):
                events = other['events'].get(other['animations'][action],[])
                other['sounds'][action] = events[0]['sound'] if events else ''
            other.update(interval=round(BASE[base]['interval']*float(nst['d_speed']),5),
                         damage=round(BASE[base]['damage']*float(nst['d_damage'])),
                         clip=int(nst['d_clip']),zoom=[55] if int(nst['d_zoom']) else [],
                         recoil=float(nst['d_recoil']),reload_time=float(nst['d_reload'])
                            or other['animation_times'][other['animations']['reload']])
            entry['alternate'] = other
        if entry.get('first_stage'):
            alternate_path = root / f'v_{modelid}_2.mdl'
            if alternate_path.is_file():
                other = {}
                self.views(other,alternate_path,key+'_alt')
                other['sounds'] = dict(entry['sounds'],shoot=self.audio(f'weapons/{key}_shoot2.wav') or entry['sounds']['shoot'])
                other['interval'] = round(entry['interval'] * (0.65 if key.startswith('infinity') else 1.2),5)
                entry.update(alternate=other,special='dual_mode')
            if 'launcher' in entry:
                entry['special'] = 'launcher'
                projectile = MODELS/'nst_wpn'/f's_{key}.mdl'
                if not projectile.exists(): projectile = MODELS/'nst_wpn/s_grenade.mdl'
                entry['projectile'] = self.model(projectile,'world',key+'_projectile')
                entry['sounds']['launch'] = self.audio(f'weapons/{key}_launcher.wav') or self.audio('weapons/m79_launcher.wav')
                entry['sounds']['explode'] = self.audio(f'weapons/{key}_exp.wav') or self.audio('weapons/m79_exp.wav')
                if 'alternate' in entry:
                    entry['alternate']['sounds'].update(launch=entry['sounds']['launch'],explode=entry['sounds']['explode'])
            if key.startswith('usas'):
                entry['special'] = ''
            if key.startswith('m134'):
                entry['special'] = 'spin'
        if entry['slot']=='grenade':
            sample = {'cake':'weapons/cakeexp','zombibomb':'nst_zombie/zombi_bomb_exp','mooncake':'weapons/mooncake_exp','heartbomb':'weapons/heartbomb_explosion',
                      'grenade_fire':'zombie_plague/grenade_explode','grenade_frost':'warcraft3/frostnova',
                      'grenade_infect':'zombie_plague/grenade_infect','grenade_flare':'items/nvg_on'}.get(key)
            entry['sounds']['explode'] = self.audio(sample+'.wav') if sample else entry['sounds']['shoot']
        return entry

    def role(self, key, name, infected=False):
        path = MODELS/'player'/key/(key+'.mdl')
        actions = dict(idle='idle1',aim='ref_aim_rifle',walk='walk',run='run',jump='jump',
                       shoot='ref_shoot_rifle',reload='ref_reload_rifle',death='death1',
                       crouch='crouch_idle', crouchwalk='crouchrun')
        if infected:
            actions.update(aim='ref_aim_knife',shoot='ref_shoot_knife')
        by_weapon = {}
        names = sequence_info(Studio(path))
        if not infected:
            actions['hurt'] = 'gut_flinch'
            for stance in ('carbine','onehanded','dualpistols','mp5','shotgun','m249','grenade','c4','knife','ak47'):
                by_weapon[stance] = {a:f'ref_{a}_{stance}' for a in ('aim','shoot','reload') if f'ref_{a}_{stance}' in names}
        clips = set(actions.values())
        for stance in by_weapon.values():
            clips.update(stance.values())
        return dict(id=key,name=name,model=self.model(path,'players',key,0,clips),animations=actions,
                    weapon_animations=by_weapon)


def convert_job(job):
    path, dest, body, sequences = job
    try:
        Studio(path).convert(dest,body,sequences)
    except Exception as exc:
        raise RuntimeError(f"Converting {path} -> {dest}") from exc
    return str(dest)


def save_json(path, data):
    save_bytes(path,(json.dumps(data, ensure_ascii=False, indent=2)+'\n').encode())


def save_bytes(path, content):
    # Keep Godot's asset import cache valid across a deterministic rebuild.
    if not path.exists() or path.read_bytes()!=content:
        path.write_bytes(content)


def save_png(image,path):
    encoded = io.BytesIO()
    image.save(encoded,format='PNG')
    save_bytes(path,encoded.getvalue())


def verify_catalog(catalog,manifest):
    """Check navigation from runtime IDs through both hands to actual glTF clips."""
    def inspect_model(path,actions=()):
        raw = (PROJECT_ROOT/path.removeprefix('res://')).read_bytes()
        assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0],path
        size = struct.unpack_from('<I',raw,12)[0]
        model = json.loads(raw[20:20+size])
        assert model['meshes'][0]['primitives'] and model['images'] and model['skins'],path
        missing = set(actions)-{clip['name'] for clip in model.get('animations',[])}
        assert not missing,(path,missing)
    def check_resources(tree):
        if isinstance(tree,dict):
            for value in tree.values():
                check_resources(value)
        elif isinstance(tree,list):
            for value in tree:
                check_resources(value)
        elif isinstance(tree,str) and tree.startswith('res://'):
            assert tree in manifest['outputs'],tree
    check_resources(catalog)
    registered = rows(CFG/'nst_player.ini', 'gb18030')
    assert set(catalog['roles']) == {row['model'] for row in registered}
    for row in registered:
        role = catalog['roles'][row['model']]
        assert role['team'] == {'1':'T','2':'CT'}[row['team']] and role['hand'] == int(row['hand'])
        assert role['preview']
    assert set(catalog['weapons'])==set(load_weapons())
    for role in [*catalog['roles'].values(),catalog['infected']]:
        actions = set(role['animations'].values())
        for group in role.get('weapon_animations',{}).values():
            actions.update(group.values())
        inspect_model(role['model'],actions)
    inspect_model(catalog['infected']['view'],catalog['infected']['view_animations'].values())
    for entry in catalog['weapons'].values():
        if 'launcher' in entry:
            for mode in (entry, entry.get('alternate',entry)):
                assert mode['sounds'].get('launch') and mode['sounds'].get('explode'),entry['id']
        inspect_model(entry['held'])
        if entry['world']:
            inspect_model(entry['world'])
        for mode in [entry]+([entry['alternate']] if 'alternate' in entry else []):
            for hand in ('0','1'):
                inspect_model(mode['view'][hand],mode['animations'].values())
            for name,events in mode['events'].items():
                assert all(0<=event['time']<=mode['animation_times'][name]+.0001 for event in events),name
        if entry['slot'] in ('primary','secondary'):
            assert entry['ammo_type'] and entry['animations']['reload'] and entry['sounds']['shoot']


def bio_round_sounds(builder, settings):
    def variants(key):
        return [builder.audio(name.strip()) for name in settings[key].split(',')]
    return dict(preparation=variants('ZOMBIE_START'), coming=variants('ZOMBIE_COMING'),
                countdown={str(i):builder.audio(settings['ZOMBIE_COUNT'] % i) for i in range(1,11)})


def add_original_role_menus(builder, roles):
    mod = GAME_ROOT / 'cstrike'
    localization = mod / 'resource/cstrike_english.txt'
    builder.inputs.add(localization)
    tokens = {key.lower(): value for key,value in
              re.findall(r'"([^"]+)"\s*"([^"]*)"', localization.read_text('utf-16'))}
    config = {row['model']:row for row in rows(CFG/'nst_player.ini','gb18030')}
    for key, role in roles.items():
        role['config_name'] = config[key]['name']
        role['original_menu'] = {}
    for team in ('CT','TER'):
        menu = mod / f'resource/UI/Classmenu_{team}.res'
        builder.inputs.add(menu)
        for block in re.findall(r'\{([^{}]+)\}',menu.read_text('utf-8-sig')):
            fields = dict(re.findall(r'"([^"]+)"\s*"([^"]*)"',block))
            command = fields.get('command','')
            match = re.search(r'nst_choose_player (\w+)',command)
            if not match or match[1] not in roles:
                continue
            key = match[1]
            role = roles[key]
            token = fields['labelText']
            label = re.sub(r'^\s*&?\d+\s+', '', tokens.get(token.lstrip('#').lower(),token)).strip()
            original = dict(label=label, field=fields['fieldName'], command=command, source=source_key(menu))
            role['original_menu'] = original
            if key in ('magui','chri','pirategirl','pirategirl2','sat'):
                role['name'] = label
            panel = mod / 'classes' / (fields['fieldName']+'.res')
            if not panel.is_file():
                continue
            builder.inputs.add(panel)
            image = re.search(r'"image"\s*"(gfx/vgui/[^"]+)"',panel.read_text('utf-8-sig',errors='replace'),re.I)
            if not image:
                continue
            art = mod / (image[1]+'.tga')
            if not art.is_file():
                continue
            original.update(panel=source_key(panel),image=source_key(art))
            builder.inputs.add(art)
            if art.stem in roles and art.stem != key:
                continue
            if not (mod/'gfx/vgui'/(key+'.tga')).is_file():
                dest = OUT/'portraits'/(key+'.png')
                with Image.open(art) as portrait:
                    save_png(portrait,dest)
                role['preview'] = builder.register(art,dest)


def infection_sprites(builder):
    sprites = {}
    for name in ('deimosexp','zb_restore_health','trap','zb_smoke','zombiebomb_exp','icon_supplybox','icon_hero','levelup','zb_respawn'):
        source = GAME_ROOT/'cstrike/sprites/nst_zombie'/(name+'.spr')
        raw = source.read_bytes()
        magic,version,_,mode,_,width,height,count,_,_,colors = struct.unpack_from('<4siiifiiifiH',raw)
        assert magic == b'IDSP' and version == 2 and mode in (0,1,2),source
        palette = raw[42:42+colors*3]
        offset = 42+colors*3
        columns = min(8,count)
        atlas = Image.new('RGBA',(columns*width,((count+columns-1)//columns)*height))
        for index in range(count):
            group,_,_,w,h = struct.unpack_from('<5i',raw,offset)
            assert group == 0 and w == width and h == height,source
            pixels = raw[offset+20:offset+20+w*h]
            if mode == 2:
                tile = Image.new('RGBA',(w,h),tuple(palette[-3:])+(255,))
                tile.putalpha(Image.frombytes('L',(w,h),pixels))
            else:
                tile = Image.frombytes('P',(w,h),pixels)
                tile.putpalette(palette)
                tile = tile.convert('RGBA')
                # Additive sprites draw black as transparent. Keep black keyed
                # out in unlit 3D rendering and preserve all colored texels.
                tile.putalpha(tile.convert('L').point(lambda n: min(255,n*5)))
            atlas.paste(tile,((index%columns)*w,(index//columns)*h))
            offset += 20+w*h
        dest = OUT/'effects'/('bio_'+name+'.png')
        dest.parent.mkdir(parents=True,exist_ok=True)
        save_png(atlas,dest)
        sprites[name] = dict(texture=builder.register(source,dest),columns=columns,width=width,height=height,count=count)
    return sprites


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs',type=int,default=6)
    parser.add_argument('--verify',action='store_true')
    args = parser.parse_args()
    if args.verify:
        manifest = json.loads(MANIFEST.read_text())
        for name, digest in manifest['inputs'].items():
            assert sha256(GAME_ROOT/name)==digest,name
        for name, record in manifest['outputs'].items():
            assert sha256(PROJECT_ROOT/name.removeprefix('res://'))==record['sha256'],name
        verify_catalog(json.loads((ASSET_ROOT/'catalog.json').read_text()),manifest)
        print('Verified',len(manifest['inputs']),'inputs and',len(manifest['outputs']),'outputs')
        return
    builder = Builder()
    builder.inputs.update((GAME_ROOT/'cstrike/resource/UI').glob('NSTWpn_*.res'))
    builder.inputs.update((GAME_ROOT/'cstrike/classes').glob('*.res'))
    builder.inputs.update((CFG/'nst_wpn_l.ini', CFG/'zp_extraitems.ini', CFG/'zombieplague.ini', CFG/'zombieplague.cfg'))
    builder.inputs.update(CFG/name for name in ('nst_wpn.ini','nst_player.ini','nst_zombie_class.ini','nst_zombie_mod3.cfg','nst_zombie_mod3.ini',
                                               'disabled-nstzb3.ini'))
    builder.inputs.update(GAME_ROOT/p for p in ('cstrike/cl_dlls/client.dll','cstrike/dlls/mp.dll',
                            'cstrike/addons/amxmodx/plugins/NST_ZbClass_Speed.amxx',
                            'cstrike/addons/amxmodx/plugins/NST_Zombie_Mod3.amxx'))
    startup = GAME_ROOT / 'cstrike/media/gamestartup.mp3'
    music_path = OUT / 'music' / startup.name
    music_path.parent.mkdir(parents=True, exist_ok=True)
    save_bytes(music_path, startup.read_bytes())
    catalog = dict(roles={}, weapons={}, menu_music=builder.register(startup,music_path))
    builder.inputs.update(GAME_ROOT / item for item in ('valve/cl_dlls/GameUI.dll','cstrike/config.cfg','configs.ini'))
    role_cfg = {row['model']:row for row in rows(CFG/'nst_player.ini','gb18030')}
    for key, row in role_cfg.items():
        role = builder.role(key,'露西亚' if key=='lciay' else row['name'])
        role.update(team={'1':'T','2':'CT'}[row['team']],sex={'1':'male','2':'female'}[row['sex']],hand=int(row['hand']))
        override = PROJECT_ROOT/'tools/portrait_overrides'/(key+'.tga')
        thumb = override if override.is_file() else GAME_ROOT/'cstrike/gfx/vgui'/(key+'.tga')
        if thumb.exists():
            dest = OUT/'portraits'/(key+'.png')
            dest.parent.mkdir(parents=True,exist_ok=True)
            with Image.open(thumb) as image:
                save_png(image,dest)
            role['preview'] = builder.register(thumb,dest)
        else:
            role['preview'] = ''
        catalog['roles'][key] = role
    classes = configparser.ConfigParser(interpolation=None)
    classes.read(CFG/'nst_zombie_class.ini',encoding='gb18030')
    mode = configparser.ConfigParser(interpolation=None,strict=False)
    mode.read(CFG/'nst_zombie_mod3.ini',encoding='gb18030')
    def claw(label, filename):
        path = MODELS/'nst_zombie'/filename
        actions = view_actions(sequence_info(Studio(path)))
        return dict(view=builder.model(path,'view',label,0,actions.values()),view_animations=actions)
    infected = {}
    for section in classes.sections():
        spec = classes[section]
        if spec.getint('BOSS'):
            continue
        class_id = section.split()[0].lower()
        plugin = GAME_ROOT/'cstrike/addons/amxmodx/plugins'/f'NST_ZbClass_{section.split()[0]}.amxx'
        builder.inputs.add(plugin)
        key = spec['MODEL']
        entry = builder.role(key+'_origin',spec['NAME'],True)
        entry.update(claw(key,f'v_knife_{key}.mdl'))
        entry['host'] = builder.role(key+'_host',spec['NAME'],True)
        if class_id == 'deimos':
            entry['host'].update(claw(key+'_host',f'v_knife_{key}_host.mdl'))
        if class_id == 'speed':
            entry['invisible'] = claw(key+'_invisible',f'v_knife_{key}_invisible.mdl')
        entry['bomb'] = claw(key+'_bomb',f'v_zombibomb_{key}.mdl')
        if class_id == 'deimos':
            entry['host']['bomb'] = claw(key+'_host_bomb',f'v_zombibomb_{key}_host.mdl')
        entry.update(config_model=key,health=1000,class_health=spec.getint('HEALTH'),founder_health=3000,
                     speed=spec.getint('SPEED'),gravity=spec.getfloat('GRAVITY'),knockback=spec.getfloat('KNOCK_BACK'))
        entry['params'] = {k:float(v) for k,v in spec.items() if re.fullmatch(r'-?\d+(?:\.\d+)?',v)}
        entry['sounds'] = {k:builder.audio(mode['Sounds'][v].split(',')[0].strip()) for k,v in
                           dict(shoot='ZOMBIE_SWING',hit='ZOMBIE_ATTACK',human_win='WIN_HUMAN',infected_win='WIN_ZOMBIE').items()}
        entry['sounds'].update({k:builder.audio(v.split(',')[0]) for k,v in spec.items() if '.wav' in v})
        entry['sounds'].update(hurt=entry['sounds']['sound_hurt1'],death=entry['sounds']['sound_death1'])
        infected[class_id] = entry
    catalog['infected'] = infected['speed']
    hero = builder.role('hero','英雄')
    hero.update(hand=0,health=mode['Hero'].getint('HEALTH'),armor=mode['Hero'].getint('ARMOR'),
                weapons=[s.strip().removeprefix('nst_') for s in mode['Hero']['WEAPONS'].split(',')])
    supply = mode['Supply Box']
    supply_coords = CFG/'nstzb/de_dust2.supplybox_spawns.cfg'
    builder.inputs.add(supply_coords)
    catalog['bio'] = dict(classes=infected,hero=hero,config={k:float(v) for k,v in mode['Config Value'].items()},
        supply=dict(items=[v.strip().removeprefix('nst_') for v in supply['SUPPLYBOX_ITEM'].split(',')],
                    models=[builder.model(GAME_ROOT/'cstrike'/v.strip(),'world',Path(v.strip()).stem) for v in supply['SUPPLYBOX_MODEL'].split(',')],
                    points={'de_dust2':[list(map(float,line.split()[:3])) for line in supply_coords.read_text().splitlines() if line.strip()]},
                    interval=supply.getint('SUPPLYBOX_TIME'),amount=supply.getint('SUPPLYBOX_NUM'),
                    concurrent=supply.getint('SUPPLYBOX_TOTAL_IN_TIME'),limit=supply.getint('SUPPLYBOX_MAX'),pickup=builder.audio(supply['SUPPLYBOX_SOUND_PICKUP']),
                    drop=builder.audio(supply['SUPPLYBOX_SOUND_DROP'])),
        trap=builder.model(MODELS/'nst_zombie/zombitrap.mdl','world','zombitrap'),
        bomb=builder.model(MODELS/'nst_zombie/w_zombibomb.mdl','world','zombibomb'),
        bomb_sound=builder.audio(mode['Zombie Bomb']['SOUND_EXP']),
        coming=builder.audio(mode['Sounds']['ZOMBIE_COMING'].split(',')[0]),
        comeback=builder.audio(mode['Sounds']['ZOMBIE_COMEBACK']))
    catalog['bio'].update(bio_round_sounds(builder, mode['Sounds']))
    plague = configparser.ConfigParser(interpolation=None,strict=False)
    plague.read(CFG/'zp_zombieclasses.ini',encoding='gb18030')
    builder.inputs.update(CFG/p for p in ('zp_zombieclasses.ini','zombieplague.cfg','zombieplague.ini','disabled-zplague.ini','disabled-nstzbs.ini'))
    builder.inputs.update(GAME_ROOT/'cstrike/addons/amxmodx/plugins'/p for p in ('zp_zclasses40.amxx','zombie_plague40.amxx','NST_ZbBoss_Heavy.amxx'))
    body = builder.role('zombie_source','Zombie Plague',True)
    claw_path = MODELS/'zombie_plague/v_knife_zombie.mdl'
    acts = view_actions(sequence_info(Studio(claw_path)))
    claw_view = dict(view=builder.model(claw_path,'view','zp_zombie',0,acts.values()),view_animations=acts)
    custom = {}
    for name in plague.sections():
        spec = plague[name]
        custom[name.split()[0].lower()] = dict(body,**claw_view,name_label=spec['NAME'],
            speed=spec.getint('SPEED'),health=spec.getint('HEALTH'),gravity=spec.getfloat('GRAVITY'),knockback=spec.getfloat('KNOCKBACK'))
    nemesis_models = [infected[k][form]['model'] if form else infected[k]['model']
                      for k,form in [('heavy','host'),('heavy',''),('speed','host'),('speed','')]]
    for key in ('zombie_drowned','zombie_origin'):
        nemesis_models.append(builder.role(key,'Nemesis',True)['model'])
    custom['nemesis'] = dict(body,**claw_view,name_label='Nemesis',models=nemesis_models,health=3600,speed=250,gravity=0.5,knockback=1)
    custom['survivor'] = dict(name_label='Survivor',models=['leet','sas'],health=100,speed=230,gravity=1.25)
    catalog['bio']['custom'] = custom
    catalog['bio']['sprites'] = infection_sprites(builder)
    catalog['bio']['knockback'] = {k:float(v) for k,v in mode['Knockback Power for Weapons'].items()}
    builder.inputs.update(CFG.parent / "plugins" / name for name in ("m203.amxx","zp_extra_m4_m203.amxx"))
    for key, entry in load_weapons().items():
        catalog['weapons'][key] = builder.gun(entry)
    inputs = {source_key(p):sha256(p) for p in sorted(builder.inputs)}
    old = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    jobs = []
    converter_hash = sha256(Path(__file__).with_name('mdl_to_gltf.py'))
    for job in builder.jobs:
        path,dest,_,_ = job
        record = builder.records[resource(dest)]
        old_record = old.get('outputs',{}).get(resource(dest),{})
        if (old.get('converter_sha256')==converter_hash and old.get('inputs',{}).get(source_key(path))==inputs[source_key(path)]
                and record=={k:v for k,v in old_record.items() if k!='sha256'} and dest.exists()
                and sha256(dest)==old_record.get('sha256')):
            continue
        jobs.append(job)
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        for _ in pool.map(convert_job,jobs):
            pass
    add_original_role_menus(builder,catalog['roles'])
    finish_images(builder,catalog)
    path = ASSET_ROOT/'catalog.json'
    save_json(path,catalog)
    builder.records[resource(path)] = dict(generator='tools/build_catalog.py')
    for key,record in builder.records.items():
        record['sha256'] = sha256(PROJECT_ROOT/key.removeprefix('res://'))
    save_json(MANIFEST,dict(converter_sha256=converter_hash,inputs={source_key(p):sha256(p) for p in sorted(builder.inputs)},
                            outputs=builder.records))
    print('Wrote',len(catalog['roles']),'human roles and',len(catalog['weapons']),'weapon entries',flush=True)


def model_preview(model_path, target, portrait=False):
    """Rasterize the converted mesh, preserving its indexed textures and cutouts."""
    import numpy as np

    data = model_path.read_bytes()
    size, = struct.unpack_from('<I',data,12)
    gltf = json.loads(data[20:20+size])
    binary = memoryview(data)[28+size:]
    def view(index):
        spec = gltf['bufferViews'][index]
        start = spec.get('byteOffset',0)
        return binary[start:start+spec['byteLength']]
    def array(index,dtype,columns):
        return np.frombuffer(view(gltf['accessors'][index]['bufferView']),dtype=dtype).reshape(-1,columns)

    triangles = []
    for part in gltf['meshes'][0]['primitives']:
        attributes = part['attributes']
        xyz = array(attributes['POSITION'],'<f4',3)
        uv = array(attributes['TEXCOORD_0'],'<f4',2)
        indices = array(part['indices'],'<u4',3)
        mat = gltf['materials'][part['material']]
        tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
        img = gltf['images'][gltf['textures'][tex]['source']]
        texture = np.array(Image.open(io.BytesIO(view(img['bufferView']))).convert('RGBA'))
        triangles.append((xyz,uv,indices,texture))
    points = np.concatenate([tri[0] for tri in triangles])
    width,height = (256,196) if portrait else (256,112)
    if portrait:
        right = np.array([.99,0,-.14])
        up = np.array([0,1,0])
        center = np.array([0,points[:,1].max()-.32,0])
        scale = height/.68
    else:
        center = points.mean(axis=0)
        _, _, axes = np.linalg.svd(points-center,full_matrices=False)
        right, up = axes[:2]
        if right[np.argmax(np.abs(right))] < 0:
            right = -right
        if up[np.argmax(np.abs(up))] < 0:
            up = -up
        xy = np.column_stack((points @ right,points @ up))
        center = right*(xy[:,0].max()+xy[:,0].min())/2 + up*(xy[:,1].max()+xy[:,1].min())/2
        scale = min((width-14)/max(np.ptp(xy[:,0]),.001),(height-12)/max(np.ptp(xy[:,1]),.001))
    front = np.cross(right,up)
    zbuf = np.full((height,width),-np.inf)
    pixels = np.zeros((height,width,4),dtype=np.uint8)
    for xyz,uv,indices,texture in triangles:
        delta = xyz-center
        screen = np.column_stack((width/2+(delta @ right)*scale,height/2-(delta @ up)*scale))
        depth = delta @ front
        for face in indices:
            tri = screen[face]
            x0,y0 = np.maximum(np.floor(tri.min(axis=0)).astype(int),[0,0])
            x1,y1 = np.minimum(np.ceil(tri.max(axis=0)).astype(int)+1,[width,height])
            if x1<=x0 or y1<=y0:
                continue
            a,b,c = tri
            ab,ac = b-a,c-a
            det = ab[0]*ac[1]-ab[1]*ac[0]
            if abs(det)<1e-6:
                continue
            yy,xx = np.ogrid[y0:y1,x0:x1]
            dx,dy = xx+.5-a[0],yy+.5-a[1]
            w1,w2 = (dx*ac[1]-dy*ac[0])/det,(ab[0]*dy-ab[1]*dx)/det
            w0 = 1-w1-w2
            z = w0*depth[face[0]]+w1*depth[face[1]]+w2*depth[face[2]]
            visible = (w0>=0)&(w1>=0)&(w2>=0)&(z>zbuf[y0:y1,x0:x1])
            if not np.any(visible):
                continue
            coords = w0[...,None]*uv[face[0]]+w1[...,None]*uv[face[1]]+w2[...,None]*uv[face[2]]
            h,w = texture.shape[:2]
            color = texture[(coords[:,:,1]*h).astype(int)%h,(coords[:,:,0]*w).astype(int)%w]
            visible &= color[:,:,3]>127
            zbuf[y0:y1,x0:x1][visible] = z[visible]
            pixels[y0:y1,x0:x1][visible] = color[visible]
    save_png(Image.fromarray(pixels),target)


def hud_art(builder, key):
    sprites = GAME_ROOT/'cstrike/sprites'
    definition = sprites/f'weapon_{key}.txt'
    for line in definition.read_text().splitlines():
        fields = line.split()
        if fields[:2] != ['weapon_s','640']:
            continue
        atlas = sprites/(fields[2]+'.spr')
        data = atlas.read_bytes()
        magic,version,_,mode,_,_,_,frames,_,_,colors = struct.unpack_from('<4siiifiiifiH',data)
        if (magic,version,mode,frames)!=(b'IDSP',2,1,1):
            raise ValueError(atlas)
        offset = 42+colors*3
        group,_,_,width,height = struct.unpack_from('<5i',data,offset)
        if group:
            raise ValueError(atlas)
        x,y,w,h = map(int,fields[3:7])
        image = Image.frombytes('P',(width,height),data[offset+20:offset+20+width*height])
        image.putpalette(data[42:offset])
        image = image.crop((x,y,x+w,y+h)).convert('RGB')
        # GoldSrc uses additive blending. Encode its intensity as alpha for UI.
        icon = Image.new('RGBA', image.size,'white')
        icon.putalpha(image.convert('L'))
        dest = OUT/'hud'/(key+'.png')
        dest.parent.mkdir(parents=True, exist_ok=True)
        save_png(icon,dest)
        builder.inputs.add(definition)
        return builder.register(atlas,dest,definition=source_key(definition),region=[x,y,w,h])
    raise ValueError('Missing large HUD icon: '+key)


def finish_images(builder,catalog):
    sprites = GAME_ROOT/'cstrike/sprites'
    mask = Image.new('RGBA',(512,512))
    arcs = []
    for name,position in (('scope_arc_nw',(0,0)),('scope_arc_ne',(256,0)),
                          ('scope_arc_sw',(0,256)),('scope_arc',(256,256))):
        arc = sprites/(name+'.tga')
        with Image.open(arc) as image:
            mask.paste(image.convert('RGBA'),position)
        arcs.append(source_key(arc))
        builder.inputs.add(arc)
    scope_by_base = {}
    for base in ('awp','scout','sg550','g3sg1'):
        definition = sprites/f'weapon_{base}.txt'
        row = next(line.split() for line in definition.read_text().splitlines()
                   if line.split()[:2]==['zoom','640'])
        reticle = sprites/(row[2]+'.spr')
        data = reticle.read_bytes()
        magic,version,_,mode,_,_,_,_,_,_,colors = struct.unpack_from('<4siiifiiifiH',data)
        if (magic,version,mode)!=(b'IDSP',2,3):
            raise ValueError(reticle)
        offset = 42+3*colors
        _,_,_,w,h = struct.unpack_from('<5i',data,offset)
        raster = Image.frombytes('P',(w,h),data[offset+20:offset+20+w*h])
        raster.putpalette(data[42:offset])
        raster.info['transparency']=255
        x,y,width,height = map(int,row[3:7])
        cross = raster.convert('RGBA').crop((x,y,x+width,y+height))
        dest = OUT/'effects'/('scope_'+row[2].lower()+'.png')
        dest.parent.mkdir(parents=True,exist_ok=True)
        save_png(Image.alpha_composite(cross.resize(mask.size,Image.Resampling.NEAREST),mask),dest)
        scope_by_base[base] = builder.register(reticle,dest,quadrants=arcs)
        builder.inputs.add(definition)
    for entry in catalog['weapons'].values():
        if entry['base'] in scope_by_base and entry['zoom']:
            entry['scope_texture'] = scope_by_base[entry['base']]
    smoke = GAME_ROOT/'cstrike/sprites/gas_puff_01.spr'
    data = smoke.read_bytes()
    magic,version,_,mode,_,_,_,count,_,_,colors = struct.unpack_from('<4siiifiiifiH',data)
    if (magic,version,mode,count)!=(b'IDSP',2,2,2):
        raise ValueError(smoke)
    offset = 42+colors*3
    frames = []
    for index in range(count):
        group,_,_,w,h = struct.unpack_from('<5i',data,offset)
        if group:
            raise ValueError(smoke)
        alpha = Image.frombytes('L',(w,h),data[offset+20:offset+20+w*h])
        puff = Image.new('RGBA',(w,h),tuple(data[39+colors*3:42+colors*3])+(255,))
        puff.putalpha(alpha)
        dest = OUT/'effects'/f'smoke_{index}.png'
        dest.parent.mkdir(parents=True,exist_ok=True)
        save_png(puff,dest)
        frames.append(builder.register(smoke,dest,frame=index))
        offset += 20+w*h
    catalog['weapons']['smokegrenade'].update(effect=frames[-1],effect_frames=frames,effect_kind='smoke')
    catalog['weapons']['flashbang']['effect_kind'] = 'screen_fade'
    for entry in catalog['roles'].values():
        if entry['preview']:
            continue
        dest = OUT/'portraits'/(entry['id']+'.png')
        model_preview(PROJECT_ROOT/entry['model'].removeprefix('res://'),dest,True)
        src = GAME_ROOT/builder.records[entry['model']]['source']
        entry['preview'] = builder.register(src,dest,render='orthographic portrait')
    originals = GAME_ROOT/'cstrike/gfx/vgui'
    aliases = {'mp5navy':'mp5','usp':'usp45','elite':'elites','knife':'knife_w'}
    hud = {key:hud_art(builder,key) for key in BASE}
    for key,entry in catalog['weapons'].items():
        entry['hud'] = hud[entry['base']]
        dest = OUT/'equipment'/(key+'.png')
        dest.parent.mkdir(parents=True,exist_ok=True)
        stems = (key,aliases.get(key,key),key+'_1',aliases.get(key,key)+'_1')
        picture = next((originals/(s+'.tga') for s in stems if (originals/(s+'.tga')).exists()),None)
        if not picture and entry.get('first_stage'):
            icon = GAME_ROOT/'cstrike/gfx/cgui'/(key+'.tga')
            if icon.is_file(): picture = icon
        if picture:
            with Image.open(picture) as image:
                save_png(image,dest)
            entry['preview'] = builder.register(picture,dest)
        elif 'nst' in entry or entry.get('first_stage'):
            model = entry['world'] or entry['held']
            model_preview(PROJECT_ROOT/model.removeprefix('res://'),dest)
            src = GAME_ROOT/builder.records[model]['source']
            entry['preview'] = builder.register(src,dest,render='orthographic equipment')
        else:
            entry['preview'] = entry['hud']


if __name__=='__main__':
    main()
