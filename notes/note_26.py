# 野果短剧 (OK影视+ / 默影视) v1
# 站点: https://1b0545.zqpjyyqv.cc/ (野果短剧, yeguodj.com 镜像; Nuxt + /api.php)
# 接口: POST {host}/api.php/api/... 表单提交, 响应 data 字段 AES-128-CBC 加密 (key 2acf7e91e9864673 / iv 1c29882d3ddfcfd6)
# 封面: pic.vojggi.cn 图片同样 AES-128-CBC 加密 (media key f5d965df75336270 / iv 97b60394abc2fbe1), 走 localProxy 解密;
#       详情页 social_cover 是明文 JPEG 直链, 列表封面解密后直出
# 播放: /api/playlet/play 返回直链 m3u8 (auth_key 时效约 1 小时, 每次现取), parse:0
# 分类: 全部/野果原创/排行榜 + 主题 7 / 设定 7 / 背景 7 (exploreList 筛选); 120 个标签已按用户要求去掉(接口仍保留, 不展示); 主题 7 野果原创与野果原创分类重名, 已并掉
import base64
import json
import math
from urllib.parse import quote

try:
    import requests as _requests
except Exception:
    _requests = None

try:
    from Crypto.Cipher import AES as _AES
except Exception:
    _AES = None

try:
    from base.spider import Spider as _CatSpider
except Exception:
    _CatSpider = None

_BASE = 'https://1b0545.zqpjyyqv.cc'
_HOST = '1b0545.zqpjyyqv.cc'
_UA = 'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36'
_API_KEY = b'2acf7e91e9864673'
_API_IV = b'1c29882d3ddfcfd6'
_IMG_KEY = b'f5d965df75336270'
_IMG_IV = b'97b60394abc2fbe1'
_FORM = {
    'bundleId': 'com.pwa.mater', 'version': '1.3.2', 'oauth_type': 'web',
    'language': 'zh', 'via': 'pwa',
    'oauth_id': '7d05538c4b8a5e74e82f93c0dab0163c', 'token': '',
    'trace_id': '7d05538c4b8a5e74e82f93c0dab0163c',
}
_PAGE_SIZE = 30
_TAGS = ["丧尸", "乡村", "乱伦", "人外", "人妻", "传说", "健身", "偷窥", "冒险", "凌辱", "出轨", "制服", "剧情向", "单身男女", "反差", "反差御姐", "古代", "古装", "古风", "台湾", "司机", "同学", "同性", "后入", "后宫", "后背摇", "复仇", "多人", "大男主", "大长腿", "夫妻", "奇幻", "女仆", "女总裁", "女神", "妖精", "姐弟", "学长", "密室", "少女", "少妇", "山村", "巨乳", "师生", "年下", "异界", "性转", "悬疑", "情侣", "成人", "抖音", "抖音风", "按摩", "换妻", "搭讪", "摔跤", "擂台", "教练", "明星", "暧昧", "暴力", "末世", "末日", "权谋", "校园", "榨精", "武侠", "母子", "求生", "派对", "清纯", "游戏", "潜规则", "灵异", "熟女", "熟母", "父女", "犯罪", "猎手", "玄幻", "现代", "甜宠", "相亲", "真人秀", "禁忌", "私教", "穿越", "精舞社", "系统", "综艺", "绿帽", "网红", "网飞", "老师", "职场", "艳遇", "花漾舞团", "虐恋", "蜜月", "裸体", "裸舞", "诱惑", "调教", "超能力", "逆袭", "都市", "采访", "重生", "闺蜜", "隐身", "露出", "顶胯裸舞", "高颜值", "魔幻", "魔改", "黑帮", "18岁少女", "NTR", "OL", "ntr"]

_THEME = [(8, '真人短剧'), (9, '魔改漫剧'), (10, '网红改编'),
          (11, 'PMV裸舞'), (47, '成人综艺'), (50, '精品里番'), (54, '3D同人')]
_SETTING = [(23, '禁忌伦理'), (24, '职场反差'), (25, '改造调教'), (26, '出轨绿帽'),
            (27, '高H剧情'), (28, '后宫多人'), (29, '逆袭系统')]
_BACKGROUND = [(39, '校园'), (40, '都市'), (41, '年代'), (43, '古代'),
               (44, '玄幻'), (45, '末世'), (46, '灵异')]


def _to_int(v, default=1):
    try:
        return int(v)
    except Exception:
        return default


def _unpad(data):
    if not data:
        return data
    pad = data[-1]
    if 0 < pad <= 16 and len(data) >= pad and data[-pad:] == bytes([pad]) * pad:
        return data[:-pad]
    return data


def _aes_cbc_decrypt(ciphertext, key, iv):
    if _AES is not None:
        try:
            return _AES.new(key, _AES.MODE_CBC, iv).decrypt(ciphertext)
        except Exception:
            pass
    return _aes_cbc_decrypt_nopad(ciphertext, key, iv)


def _decrypt_api_data(data_b64):
    try:
        raw = base64.b64decode(str(data_b64).replace(' ', '+'))
        pt = _unpad(_aes_cbc_decrypt(raw, _API_KEY, _API_IV))
        return json.loads(pt.decode('utf-8'))
    except Exception:
        return None


def _decrypt_image(raw):
    try:
        return _unpad(_aes_cbc_decrypt(bytes(raw), _IMG_KEY, _IMG_IV))
    except Exception:
        return None


def _sniff_image(data):
    if not data:
        return None, None
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        return 'image/png', data
    if data[:3] == b'\xff\xd8\xff':
        return 'image/jpeg', data
    if data[:6] in (b'GIF87a', b'GIF89a'):
        return 'image/gif', data
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return 'image/webp', data
    return None, None


# --- 纯 Python AES-128 解密 (Crypto 不可用时的兜底, 仅解密) ---
SBOX = (
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
)
INV_SBOX = (
    0x52,0x09,0x6a,0xd5,0x30,0x36,0xa5,0x38,0xbf,0x40,0xa3,0x9e,0x81,0xf3,0xd7,0xfb,
    0x7c,0xe3,0x39,0x82,0x9b,0x2f,0xff,0x87,0x34,0x8e,0x43,0x44,0xc4,0xde,0xe9,0xcb,
    0x54,0x7b,0x94,0x32,0xa6,0xc2,0x23,0x3d,0xee,0x4c,0x95,0x0b,0x42,0xfa,0xc3,0x4e,
    0x08,0x2e,0xa1,0x66,0x28,0xd9,0x24,0xb2,0x76,0x5b,0xa2,0x49,0x6d,0x8b,0xd1,0x25,
    0x72,0xf8,0xf6,0x64,0x86,0x68,0x98,0x16,0xd4,0xa4,0x5c,0xcc,0x5d,0x65,0xb6,0x92,
    0x6c,0x70,0x48,0x50,0xfd,0xed,0xb9,0xda,0x5e,0x15,0x46,0x57,0xa7,0x8d,0x9d,0x84,
    0x90,0xd8,0xab,0x00,0x8c,0xbc,0xd3,0x0a,0xf7,0xe4,0x58,0x05,0xb8,0xb3,0x45,0x06,
    0xd0,0x2c,0x1e,0x8f,0xca,0x3f,0x0f,0x02,0xc1,0xaf,0xbd,0x03,0x01,0x13,0x8a,0x6b,
    0x3a,0x91,0x11,0x41,0x4f,0x67,0xdc,0xea,0x97,0xf2,0xcf,0xce,0xf0,0xb4,0xe6,0x73,
    0x96,0xac,0x74,0x22,0xe7,0xad,0x35,0x85,0xe2,0xf9,0x37,0xe8,0x1c,0x75,0xdf,0x6e,
    0x47,0xf1,0x1a,0x71,0x1d,0x29,0xc5,0x89,0x6f,0xb7,0x62,0x0e,0xaa,0x18,0xbe,0x1b,
    0xfc,0x56,0x3e,0x4b,0xc6,0xd2,0x79,0x20,0x9a,0xdb,0xc0,0xfe,0x78,0xcd,0x5a,0xf4,
    0x1f,0xdd,0xa8,0x33,0x88,0x07,0xc7,0x31,0xb1,0x12,0x10,0x59,0x27,0x80,0xec,0x5f,
    0x60,0x51,0x7f,0xa9,0x19,0xb5,0x4a,0x0d,0x2d,0xe5,0x7a,0x9f,0x93,0xc9,0x9c,0xef,
    0xa0,0xe0,0x3b,0x4d,0xae,0x2a,0xf5,0xb0,0xc8,0xeb,0xbb,0x3c,0x83,0x53,0x99,0x61,
    0x17,0x2b,0x04,0x7e,0xba,0x77,0xd6,0x26,0xe1,0x69,0x14,0x63,0x55,0x21,0x0c,0x7d,
)
RCON = (0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1b,0x36)

def _gmul(a, b):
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

# Precomputed GF multiplication tables for InvMixColumns coefficients
def _make_mul_table(c):
    return bytes(_gmul(x, c) for x in range(256))
MUL9  = _make_mul_table(9)
MUL11 = _make_mul_table(11)
MUL13 = _make_mul_table(13)
MUL14 = _make_mul_table(14)

def _expand_key(key):
    w = [list(key[i*4:(i+1)*4]) for i in range(4)]
    for i in range(4, 44):
        temp = list(w[i-1])
        if i % 4 == 0:
            temp = [SBOX[temp[1]] ^ RCON[i//4 - 1], SBOX[temp[2]], SBOX[temp[3]], SBOX[temp[0]]]
        w.append([w[i-4][j] ^ temp[j] for j in range(4)])
    rk = []
    for r in range(11):
        rk.append(bytes(b for word in w[r*4:(r+1)*4] for b in word))
    return rk

def _decrypt_block(block, rk):
    s = bytes(a ^ b for a, b in zip(block, rk[10]))
    for rnd in range(9, 0, -1):
        # inv shift rows
        s = bytes([s[0], s[13], s[10], s[7], s[4], s[1], s[14], s[11],
                   s[8], s[5], s[2], s[15], s[12], s[9], s[6], s[3]])
        # inv sub bytes
        s = bytes(INV_SBOX[b] for b in s)
        # add round key
        rkb = rk[rnd]
        s = bytes(a ^ b for a, b in zip(s, rkb))
        # inv mix columns (table lookups)
        o = bytearray(16)
        for c in range(4):
            a0, a1, a2, a3 = s[4*c], s[4*c+1], s[4*c+2], s[4*c+3]
            o[4*c]   = MUL14[a0] ^ MUL11[a1] ^ MUL13[a2] ^ MUL9[a3]
            o[4*c+1] = MUL9[a0]  ^ MUL14[a1] ^ MUL11[a2] ^ MUL13[a3]
            o[4*c+2] = MUL13[a0] ^ MUL9[a1]  ^ MUL14[a2] ^ MUL11[a3]
            o[4*c+3] = MUL11[a0] ^ MUL13[a1] ^ MUL9[a2]  ^ MUL14[a3]
        s = bytes(o)
    s = bytes([s[0], s[13], s[10], s[7], s[4], s[1], s[14], s[11],
               s[8], s[5], s[2], s[15], s[12], s[9], s[6], s[3]])
    s = bytes(INV_SBOX[b] for b in s)
    s = bytes(a ^ b for a, b in zip(s, rk[0]))
    return s


def _aes_cbc_decrypt_nopad(ciphertext, key, iv):
    rk = _expand_key(key)
    out = bytearray()
    prev = iv
    for i in range(0, len(ciphertext), 16):
        blk = _decrypt_block(ciphertext[i:i+16], rk)
        out += bytes(a ^ b for a, b in zip(blk, prev))
        prev = ciphertext[i:i+16]
    return bytes(out)





class _Client:
    """野果短剧 API 客户端"""

    def __init__(self):
        self._session = _requests.Session() if _requests is not None else None
        self._pic_cache = {}

    def _fetch(self, url, method='GET', body=None, headers=None, timeout=15):
        if self._session is not None:
            try:
                if method == 'GET':
                    r = self._session.get(url, headers=headers, timeout=timeout)
                else:
                    r = self._session.post(url, headers=headers, data=body, timeout=timeout)
                return r.status_code, r.content
            except Exception:
                return 0, b''
        import urllib.request
        import urllib.error
        try:
            data = body if isinstance(body, (bytes, type(None))) else str(body).encode('utf-8')
            req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as e:
            try:
                return e.code, e.read()
            except Exception:
                return e.code, b''
        except Exception:
            return 0, b''

    def _headers(self):
        return {
            'User-Agent': _UA,
            'Accept': 'application/json',
            'Referer': _BASE + '/',
            'Origin': _BASE,
        }

    def api(self, path, extra=None):
        """POST /api.php{path}, 表单提交, 解密 data 字段; 失败重试 2 次"""
        from urllib.parse import urlencode
        body = dict(_FORM)
        if extra:
            body.update(extra)
        payload = urlencode(body)
        headers = dict(self._headers())
        headers['Content-Type'] = 'application/x-www-form-urlencoded'
        for _ in range(3):
            status, content = self._fetch(_BASE + '/api.php' + path, method='POST',
                                          body=payload, headers=headers, timeout=15)
            if status != 200 or not content:
                continue
            try:
                j = json.loads(content.decode('utf-8', 'ignore'))
            except Exception:
                continue
            if not isinstance(j, dict) or 'data' not in j:
                continue
            inner = _decrypt_api_data(j['data'])
            if not isinstance(inner, dict):
                continue
            if inner.get('status') == 1:
                return inner.get('data')
            return None
        return None

    def classes(self):
        classes = [
            {'type_id': 'all', 'type_name': '全部'},
            {'type_id': 'orig', 'type_name': '野果原创'},
            {'type_id': 'rank', 'type_name': '排行榜'},
        ]
        for vid, name in _THEME:
            classes.append({'type_id': 'theme_%d' % vid, 'type_name': name})
        for vid, name in _SETTING:
            classes.append({'type_id': 'set_%d' % vid, 'type_name': name})
        for vid, name in _BACKGROUND:
            classes.append({'type_id': 'bg_%d' % vid, 'type_name': name})
        return classes

    def _pic(self, item, proxy_fn):
        """列表封面: 加密图走 localProxy 解密; proxy_fn 为 None 时返回原地址(不解密, 仅兜底)"""
        url = (item or {}).get('cover') or ''
        if not url:
            return ''
        if proxy_fn is not None:
            return proxy_fn({'u': url})
        return url

    def _item(self, v, proxy_fn):
        vid = str(v.get('video_id') or v.get('id') or '')
        if not vid:
            return None
        remarks = str(v.get('play_count_text') or v.get('play_count') or '')
        st = v.get('serialize_status_text') or ''
        if st:
            remarks = (remarks + ' · ' + st) if remarks else st
        return {
            'vod_id': vid,
            'vod_name': str(v.get('title') or ''),
            'vod_pic': self._pic(v, proxy_fn),
            'vod_remarks': remarks,
        }

    def _paged(self, data, page, proxy_fn, total_key='total', limit=30):
        if not isinstance(data, dict):
            return {'list': [], 'page': page, 'pagecount': 0, 'limit': limit, 'total': 0}
        items = []
        for v in data.get('list') or []:
            it = self._item(v, proxy_fn)
            if it:
                items.append(it)
        total = _to_int(data.get('total'), 0)
        if data.get('total_pages'):
            pagecount = _to_int(data.get('total_pages'), 0)
        else:
            pagecount = int(math.ceil(total / limit)) if total > 0 else 0
        if pagecount > 200:
            pagecount = 200
        return {'list': items, 'page': page, 'pagecount': pagecount,
                'limit': limit, 'total': total}

    def home_list(self, proxy_fn):
        data = self.api('/api/theater/exploreList', {'page': 1})
        return self._paged(data, 1, proxy_fn)

    def list_by_type(self, type_id, page, proxy_fn):
        if type_id == 'all':
            data = self.api('/api/theater/exploreList', {'page': page})
            return self._paged(data, page, proxy_fn)
        if type_id == 'orig':
            data = self.api('/api/theater/originalList', {'page': page})
            return self._paged(data, page, proxy_fn)
        if type_id == 'rank':
            data = self.api('/api/theater/videoRank', {'page': page})
            return self._paged(data, page, proxy_fn)
        if type_id.startswith('theme_'):
            data = self.api('/api/theater/exploreList',
                            {'theme': type_id[6:], 'page': page})
            return self._paged(data, page, proxy_fn)
        if type_id.startswith('set_'):
            data = self.api('/api/theater/exploreList',
                            {'setting': type_id[4:], 'page': page})
            return self._paged(data, page, proxy_fn)
        if type_id.startswith('bg_'):
            data = self.api('/api/theater/exploreList',
                            {'background': type_id[3:], 'page': page})
            return self._paged(data, page, proxy_fn)
        if type_id.startswith('tag_'):
            data = self.api('/api/theater/tagList',
                            {'tag': type_id[4:], 'page': page, 'limit': 30})
            return self._paged(data, page, proxy_fn)
        data = self.api('/api/theater/exploreList', {'page': page})
        return self._paged(data, page, proxy_fn)

    def search(self, keyword, page, proxy_fn):
        data = self.api('/api/search/result', {'keyword': keyword, 'page': page})
        if not isinstance(data, dict):
            return {'list': [], 'page': page, 'pagecount': 0, 'limit': 10, 'total': 0}
        items = []
        for v in data.get('list') or []:
            it = self._item(v, proxy_fn)
            if it:
                items.append(it)
        total = _to_int(data.get('total'), 0)
        limit = _to_int(data.get('limit'), 10) or 10
        pagecount = int(math.ceil(total / limit)) if total > 0 else 0
        if pagecount > 200:
            pagecount = 200
        return {'list': items, 'page': page, 'pagecount': pagecount,
                'limit': limit, 'total': total}

    def detail(self, vid, proxy_fn):
        data = self.api('/api/playlet/detail', {'video_id': vid})
        if not isinstance(data, dict):
            return None
        episodes = data.get('episodes') or []
        plays = []
        for i, ep in enumerate(episodes):
            epid = ep.get('id')
            if epid is None:
                continue
            title = str(ep.get('title') or ('第%d集' % _to_int(ep.get('sort'), i + 1)))
            plays.append('%s$%s|%s' % (title, vid, epid))
        pic = data.get('social_cover') or ''
        if not pic:
            pic = self._pic(data, proxy_fn)
        remarks = str(data.get('serialize_status_text') or '')
        cnt = _to_int(data.get('episode_count'), len(episodes))
        if cnt:
            remarks = (remarks + ' · %d集' % cnt) if remarks else ('%d集' % cnt)
        return {
            'vod_id': str(vid),
            'vod_name': str(data.get('title') or ''),
            'vod_pic': pic,
            'vod_remarks': remarks,
            'vod_content': str(data.get('description') or ''),
            'vod_play_from': '野果',
            'vod_play_url': '#'.join(plays),
        }

    def playback(self, vid, epid):
        data = self.api('/api/playlet/play', {
            'playlet_id': vid, 'video_id': vid, 'host': _HOST, 'episode_id': epid})
        if not isinstance(data, dict):
            return None
        url = (data.get('video_url') or '').strip()
        if not url:
            url = (data.get('video_url_h265') or '').strip()
        if url:
            return {'parse': 0, 'url': url, 'header': {}}
        return {'parse': 1, 'url': '%s/drama/video/%s/' % (_BASE, vid), 'header': {}}

    def fetch_image(self, url):
        if url in self._pic_cache:
            return self._pic_cache[url]
        for _ in range(2):
            status, content = self._fetch(url, headers={'User-Agent': _UA}, timeout=15)
            if status == 200 and content:
                dec = _decrypt_image(content)
                mime, data = _sniff_image(dec) if dec else (None, None)
                if mime:
                    if len(self._pic_cache) > 60:
                        self._pic_cache.clear()
                    self._pic_cache[url] = (mime, data)
                    return mime, data
                # 未加密的明文图直接回
                mime, data = _sniff_image(content)
                if mime:
                    if len(self._pic_cache) > 60:
                        self._pic_cache.clear()
                    self._pic_cache[url] = (mime, data)
                    return mime, data
        return None, None




class Spider(_CatSpider if _CatSpider is not None else object):
    def getName(self):
        return '野果短剧'

    def init(self, extend):
        self._client = _Client()
        return []

    def _proxy(self, params):
        # Pobox/OK影视 base.spider 提供的是 getProxyUrl()，没有 proxyUrl()；
        # 原写法抛异常被吞掉后 vod_pic 恒为空字符串，封面全部不显示。
        try:
            from urllib.parse import quote as _q
            base = self.getProxyUrl()
            if base:
                sep = '' if base.endswith(('&', '?')) else ('&' if '?' in base else '?')
                return base + sep + 'u=' + _q(str((params or {}).get('u') or ''), safe='')
        except Exception:
            pass
        return str((params or {}).get('u') or '')

    def homeContent(self, filter):
        data = self._client.home_list(self._proxy)
        return {'class': self._client.classes(), 'filters': {}, 'list': data['list']}

    def homeVideoContent(self):
        data = self._client.home_list(self._proxy)
        return data

    def categoryContent(self, tid, pg, filter, extend):
        page = _to_int(pg, 1)
        return self._client.list_by_type(str(tid), page, self._proxy)

    def detailContent(self, ids):
        vid = str(ids[0]) if ids else ''
        d = self._client.detail(vid, self._proxy)
        if not d:
            return {'list': []}
        return {'list': [d]}

    def searchContent(self, key, quick, pg=1):
        page = _to_int(pg, 1)
        return self._client.search(str(key), page, self._proxy)

    def playerContent(self, flag, pid, vipFlags):
        vid, epid = '', ''
        s = str(pid or '')
        if '|' in s:
            vid, epid = s.split('|', 1)
        else:
            vid, epid = s, '1'
        res = self._client.playback(vid.strip(), epid.strip())
        if res:
            return res
        return {'parse': 1, 'url': '%s/drama/video/%s/' % (_BASE, vid), 'header': {}}

    def localProxy(self, param):
        try:
            import json as _json
            if isinstance(param, str):
                try:
                    param = _json.loads(param)
                except Exception:
                    param = {}
            if isinstance(param, dict):
                url = param.get('u') or param.get('url') or ''
            elif isinstance(param, str):
                from urllib.parse import parse_qs as _pq, unquote as _uq
                _qs = _pq(param)
                url = (_qs.get('u') or _qs.get('url') or [''])[0]
                url = _uq(url) if url else ''
            else:
                url = ''
            if not url:
                return [404, 'text/plain', b'']
            mime, data = self._client.fetch_image(url)
            if mime and data:
                return [200, mime, data]
            return [404, 'text/plain', b'']
        except Exception:
            return [404, 'text/plain', b'']
