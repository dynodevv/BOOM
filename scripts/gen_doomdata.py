#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
# Part of BOOM. Generates Blood tables derived from id Software's GPLv2 DOOM 1.10 source.
# Copyright (C) 1993-1996 id Software, Inc.; Copyright (C) ZeniMax Media Inc.
# Copyright (C) 2026 dynodevv. Licensed under GNU GPL version 2 (see LICENSE and NOTICE).
"""Generate src/doomdata.blood from vanilla DOOM 1.10 info.c/info.h/sounds.c/sounds.h/m_random.c/p_mobj.h.
Usage: gen_doomdata.py /path/to/linuxdoom-1.10 > src/doomdata.blood"""
import re, sys, os

SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/opencode/doom-src/linuxdoom-1.10'
def read(name): return open(os.path.join(SRC, name)).read()

info_c = read('info.c'); info_h = read('info.h'); sounds_h = read('sounds.h'); sounds_c = read('sounds.c')
random_c = read('m_random.c'); p_mobj_h = read('p_mobj.h')

# sprites
spr_enum = re.findall(r'\b(SPR_\w+)\b', info_h[info_h.index('typedef enum'):info_h.index('spritenum_t')])
# sprnames from info.c
m = re.search(r'char \*sprnames\[NUMSPRITES\] = \{(.*?)\};', info_c, re.S)
sprnames = re.findall(r'"([^"]+)"', m.group(1))
assert len(spr_enum) == len(sprnames), (len(spr_enum), len(sprnames))
spr_idx = {name: i for i, name in enumerate(spr_enum)}

# states enum
st_enum_block = info_h[info_h.index('S_NULL,'):info_h.index('} statenum_t')]
st_enum = re.findall(r'\b(S_\w+)\b', st_enum_block)
st_idx = {name: i for i, name in enumerate(st_enum)}

# states table
a = info_c.index('state_t\tstates[NUMSTATES] = {')
b = info_c.index('\n};', a)
state_lines = [l.strip() for l in info_c[a:b].split('\n') if l.strip().startswith('{')]
assert len(state_lines) == len(st_enum), (len(state_lines), len(st_enum))
actions = set(); states = []
for i, line in enumerate(state_lines):
    mm = re.match(r'\{(\w+),(-?\d+),(-?\d+),\{(\w+)\},(\w+),(-?\d+),(-?\d+)\}', line)
    assert mm, line
    sp, fr, ti, ac, nx, m1, m2 = mm.groups()
    assert sp in spr_idx and nx in st_idx, (line, nx)
    actions.add(ac)
    states.append((spr_idx[sp], int(fr), int(ti), ac, st_idx[nx], int(m1), int(m2)))

action_list = sorted(actions - {'NULL'})
act_idx = {a: i + 1 for i, a in enumerate(action_list)}

# sounds enum & names
snd_enum_block = sounds_h[sounds_h.index('sfx_None,'):sounds_h.index('} sfxenum_t')]
snd_enum = re.findall(r'\b(sfx_\w+)\b', snd_enum_block)
mm = re.search(r'sfxinfo_t S_sfx\[\] =\s*\{(.*?)\n\};', sounds_c, re.S)
sfx_body_all = mm.group(1)
snd_names = re.findall(r'\{\s*"([^"]+)"', sfx_body_all)
assert len(snd_enum) == len(snd_names), (len(snd_enum), len(snd_names))
snd_idx = {name: i for i, name in enumerate(snd_enum)}

# flags from p_mobj.h
flag_vals = {}
for mm in re.finditer(r'\b(MF_\w+)\s*=\s*(0x[0-9a-fA-F]+|\d+)', p_mobj_h):
    flag_vals[mm.group(1)] = int(mm.group(2), 0)

# mobjinfo table
c = info_c.index('mobjinfo_t mobjinfo[NUMMOBJTYPES] = {')
d = info_c.index('\n};', c)
mb = info_c[c:d] + ',\n'
# blocks start with '{ // MT_' and end with '\n    },'
blocks = re.findall(r'\{\s*//\s*(MT_\w+)\s*\n(.*?)\n\s*\},', mb, re.S)
mt_enum_block = info_h[info_h.index('MT_PLAYER,'):info_h.index('} mobjtype_t')]
mt_enum = re.findall(r'\b(MT_\w+)\b', mt_enum_block)
assert len(blocks) == len(mt_enum), (len(blocks), len(mt_enum))
assert [x[0] for x in blocks] == mt_enum

def eval_fixed(expr):
    # expressions like 20*FRACUNIT, 16*FRACUNIT, FRACUNIT*3, 0
    e = expr.strip()
    if e == 'FRACUNIT': return 65536
    mm = re.match(r'^(\d+)\s*\*\s*FRACUNIT$', e)
    if mm: return int(mm.group(1)) * 65536
    mm = re.match(r'^FRACUNIT\s*\*\s*(\d+)$', e)
    if mm: return int(mm.group(1)) * 65536
    try: return int(e, 0)
    except: raise ValueError('bad fixed expr: ' + expr)

mobjs = []
for mt, body in blocks:
    fields = {}
    for line in body.split('\n'):
        mm = re.match(r'^\s*([^/]+?)\s*,?\s*//\s*(\w+)', line)
        if mm:
            fields[mm.group(2)] = mm.group(1).strip()
    if len(fields) != 23:
        print('WARN fields', mt, len(fields), fields.keys(), file=sys.stderr)
    def st(name):
        v = fields[name]
        if v in st_idx: return st_idx[v]
        return int(v, 0)
    def snd(name):
        f = fields[name]
        if f in snd_idx: return snd_idx[f]
        return int(f, 0)
    # flags expression uses MF_ constants; keep as-is (u32 constants emitted below)
    flags_expr = fields['flags']
    for fn in re.findall(r'\bMF_\w+\b', flags_expr):
        assert fn in flag_vals, (mt, fn)
    mobjs.append(dict(
        name=mt,
        doomednum=int(fields['doomednum'], 0),
        spawnstate=st('spawnstate'), spawnhealth=int(fields['spawnhealth']),
        seestate=st('seestate'), seesound=snd('seesound'), reactiontime=int(fields['reactiontime']),
        attacksound=snd('attacksound'), painstate=st('painstate'), painchance=int(fields['painchance']),
        painsound=snd('painsound'), meleestate=st('meleestate'), missilestate=st('missilestate'),
        deathstate=st('deathstate'), xdeathstate=st('xdeathstate'), deathsound=snd('deathsound'),
        speed=eval_fixed(fields['speed']), radius=eval_fixed(fields['radius']), height=eval_fixed(fields['height']),
        mass=int(fields['mass']), damage=int(fields['damage']), activesound=snd('activesound'),
        flags_expr=flags_expr, raisestate=st('raisestate'),
    ))

# rndtable
mm = re.search(r'rndtable\[256\] = \{(.*?)\};', random_c, re.S)
rnd = [int(x) for x in re.findall(r'\d+', mm.group(1))]
assert len(rnd) == 256, len(rnd)

# tantoangle table (tables.c)
tt = read('tables.c')
ta = tt.index('angle_t tantoangle[2049]')
tb = tt.index('};', ta)
tanto = [int(x) for x in re.findall(r'\d+', tt[ta:tb].split('{',1)[1])]
assert len(tanto) == 2049, len(tanto)

out = []
out.append('// SPDX-License-Identifier: GPL-2.0-only')
out.append('// GENERATED by scripts/gen_doomdata.py from vanilla DOOM 1.10 sources. Do not edit by hand.')
out.append('// Derived from id Software\'s linuxdoom-1.10 info.c/info.h/sounds.c/sounds.h/m_random.c/p_mobj.h.')
out.append('// Copyright (C) 1993-1996 id Software, Inc.; Copyright (C) ZeniMax Media Inc.')
out.append('// Copyright (C) 2026 dynodevv. Licensed under GNU GPL version 2 (see LICENSE and NOTICE).')
out.append('namespace boom')
out.append('')
out.append('pub const FRACUNIT: i64 = 65536i64')
out.append('pub const DOOM_NUMSTATES: u64 = %d' % len(states))
out.append('pub const DOOM_NUMMOBJTYPES: u64 = %d' % len(mobjs))
out.append('')
out.append('@derive(Copy)')
out.append('pub struct DoomState {')
out.append('    pub sprite: u32')
out.append('    pub spr_code: u32')
out.append('    pub frame: u8')
out.append('    pub fullbright: bool')
out.append('    pub tics: i32')
out.append('    pub action: u16')
out.append('    pub next: u16')
out.append('    pub misc1: i32')
out.append('    pub misc2: i32')
out.append('}')
out.append('')
out.append('@derive(Copy)')
out.append('pub struct DoomMobjInfo {')
for f,t in [('doomednum','i32'),('spawnstate','u16'),('spawnhealth','i32'),('seestate','u16'),('seesound','u16'),('reactiontime','i32'),('attacksound','u16'),('painstate','u16'),('painchance','i32'),('painsound','u16'),('meleestate','u16'),('missilestate','u16'),('deathstate','u16'),('xdeathstate','u16'),('deathsound','u16'),('speed','i64'),('radius','i64'),('height','i64'),('mass','i32'),('damage','i32'),('activesound','u16'),('flags','u32'),('raisestate','u16')]:
    out.append('    pub %s: %s' % (f,t))
out.append('}')
out.append('')
# flags
for name,val in sorted(flag_vals.items(), key=lambda kv: kv[1]):
    out.append('pub const %s: u32 = %du32' % (name, val))
out.append('')
# state constants
for i,name in enumerate(st_enum):
    out.append('pub const %s: u16 = %du16' % (name, i))
out.append('pub const NUMSTATES: u16 = %du16' % len(st_enum))
out.append('')
# mobj type constants
for i,name in enumerate(mt_enum):
    out.append('pub const %s: i32 = %di32' % (name, i))
out.append('')
# action constants
out.append('pub const ACT_NONE: u16 = 0u16')
for name in action_list:
    out.append('pub const ACT_%s: u16 = %du16' % (name, act_idx[name]))
out.append('')
# sounds
for i,name in enumerate(snd_enum):
    out.append('pub const %s: u16 = %du16' % (name, i))
out.append('pub const SFX_NAMES: [str; %d] = [' % len(snd_names))
for n in snd_names:
    out.append('    "%s",' % n.upper())
out.append(']')
out.append('')
# Sound effect metadata (singularity, priority, link, pitch, volume) from sounds.c
sfx_body = sfx_body_all
sfx_rows = [x.strip() for x in sfx_body.split('\n') if x.strip().startswith('{')]
sfx_meta = []
for row in sfx_rows:
    rm = re.match(r'\{\s*"([^"]*)"\s*,\s*(true|false)\s*,\s*(-?\d+)\s*,\s*([^,]+?)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,', row)
    assert rm, row
    nm, sing, prio, link, pitch, vol = rm.groups()
    link_idx = -1
    if link != '0':
        lm = re.search(r'&S_sfx\[(\w+)\]', link)
        assert lm and lm.group(1) in snd_idx, (row, link)
        link_idx = snd_idx[lm.group(1)]
    sfx_meta.append((sing == 'true', int(prio), link_idx, int(pitch), int(vol)))
assert len(sfx_meta) == len(snd_names), (len(sfx_meta), len(snd_names))
out.append('pub const SFX_SINGULARITY: [bool; %d] = [' % len(sfx_meta))
out.append('    ' + ', '.join('true' if x[0] else 'false' for x in sfx_meta) + ',')
out.append(']')
out.append('pub const SFX_PRIORITY: [i32; %d] = [' % len(sfx_meta))
out.append('    ' + ', '.join('%di32' % x[1] for x in sfx_meta) + ',')
out.append(']')
out.append('pub const SFX_LINK: [i32; %d] = [' % len(sfx_meta))
out.append('    ' + ', '.join('%di32' % x[2] for x in sfx_meta) + ',')
out.append(']')
out.append('pub const SFX_PITCH: [i32; %d] = [' % len(sfx_meta))
out.append('    ' + ', '.join('%di32' % x[3] for x in sfx_meta) + ',')
out.append(']')
out.append('pub const SFX_VOLUME: [i32; %d] = [' % len(sfx_meta))
out.append('    ' + ', '.join('%di32' % x[4] for x in sfx_meta) + ',')
out.append(']')
out.append('')
# states array
out.append('pub const STATES: [DoomState; %d] = [' % len(states))
for (sp, fr, ti, ac, nx, m1, m2) in states:
    out.append('    DoomState { sprite: %du32, spr_code: sprite_code("%s"), frame: %du8, fullbright: %s, tics: %di32, action: %du16, next: %du16, misc1: %di32, misc2: %di32 },' % (
        sp, sprnames[sp], fr & 0x7fff, 'true' if (fr & 0x8000) else 'false', ti, act_idx.get(ac,0), nx, m1, m2))
out.append(']')
out.append('')
# mobjinfo array
out.append('pub const MOBJINFO: [DoomMobjInfo; %d] = [' % len(mobjs))
for m_ in mobjs:
    flags = m_['flags_expr']
    out.append('    DoomMobjInfo { doomednum: %di32, spawnstate: %du16, spawnhealth: %di32, seestate: %du16, seesound: %du16, reactiontime: %di32, attacksound: %du16, painstate: %du16, painchance: %di32, painsound: %du16, meleestate: %du16, missilestate: %du16, deathstate: %du16, xdeathstate: %du16, deathsound: %du16, speed: %di64, radius: %di64, height: %di64, mass: %di32, damage: %di32, activesound: %du16, flags: %s, raisestate: %du16 },' % (
        m_['doomednum'], m_['spawnstate'], m_['spawnhealth'], m_['seestate'], m_['seesound'], m_['reactiontime'], m_['attacksound'], m_['painstate'], m_['painchance'], m_['painsound'], m_['meleestate'], m_['missilestate'], m_['deathstate'], m_['xdeathstate'], m_['deathsound'], m_['speed'], m_['radius'], m_['height'], m_['mass'], m_['damage'], m_['activesound'], flags, m_['raisestate']))
out.append(']')
out.append('')
# rnd table
out.append('pub const RNDTABLE: [u8; 256] = [')
for i in range(0, 256, 16):
    out.append('    ' + ', '.join('%du8' % x for x in rnd[i:i+16]) + ',')
out.append(']')
out.append('')
# sprite names
out.append('pub const TANTOANGLE: [u32; 2049] = [')
for i in range(0, 2049, 8):
    out.append('    ' + ', '.join('%du32' % x for x in tanto[i:i+8]) + ',')
out.append(']')
out.append('')
out.append('pub const SPRNAMES: [str; %d] = [' % len(sprnames))
for n in sprnames: out.append('    "%s",' % n.upper())
out.append(']')
out.append('')
sys.stdout.write('\n'.join(out))
