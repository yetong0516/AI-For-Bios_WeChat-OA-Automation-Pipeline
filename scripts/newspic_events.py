"""国内 AI4S 线下活动。日程索引、星期和通知二维码均由单场记录派生。"""
from __future__ import annotations

import base64
import html
import io
import math
from datetime import date
from pathlib import Path
from urllib.parse import urlparse


SECTION = "线下活动"
PER_PAGE = 8
LIMITS = {
    "city": (2, 8), "headline": (4, 28), "short": (3, 13), "organizer": (2, 29),
    "speaker": (2, 22), "speaker_role": (2, 8), "affiliation": (2, 34),
    "summary": (12, 96), "time": (3, 36), "venue": (4, 40), "access": (4, 41),
}
FIELDS = (*LIMITS, "start", "url")
STYLE = Path(__file__).resolve().parents[1] / "templates" / "newspic_events.css"


def valid_roles(roles):
    count = roles.count("event")
    return count >= 2 and roles == ["cover"] + ["schedule"] * math.ceil(count / PER_PAGE) + ["event"] * count


def validate_schedule(data):
    problems = []
    seen = set()
    brief_links = set()
    try:
        issue = date.fromisoformat(data["date"])
    except (KeyError, ValueError, TypeError):
        return ["缺有效的合集日期"]

    def check_items(items, is_brief):
        previous = issue
        for n, card in items:
            if not isinstance(card, dict):
                problems.append(f"图{n}活动条目格式错误")
                continue
            fields = ("start", "city", "short", "speaker", "slot", "where", "url", "image") if is_brief else FIELDS
            if card.get("layout") == "forum" and not is_brief:
                fields = tuple(k for k in fields if k != "affiliation")
            for field in fields:
                if not isinstance(card.get(field), str) or not card[field].strip():
                    problems.append(f"图{n}缺有效字段 {field}")
            try:
                first = date.fromisoformat(card["start"])
                last = date.fromisoformat(card.get("end", card["start"]))
                if first < issue or first < previous or last < first:
                    problems.append(f"图{n}日期已过、倒序或结束日在开始日前")
                previous = first
            except (KeyError, ValueError, TypeError):
                problems.append(f"图{n}日期应为 YYYY-MM-DD")
            link = str(card.get("url", ""))
            try:
                parsed = urlparse(link)
                if parsed.scheme not in ("https", "http") or not parsed.hostname or parsed.username or any(c.isspace() for c in link):
                    raise ValueError
            except ValueError:
                problems.append(f"图{n}通知链接无效")
            if link in brief_links:
                problems.append(f"图{n}与速览页重复")
            if is_brief:
                brief_links.add(link)
            identity = tuple(str(card.get(k, "")).strip() for k in ("city", "start", "short"))
            if identity in seen:
                problems.append(f"图{n}活动重复")
            seen.add(identity)

    calendars = [c for c in data["cards"] if c["role"] == "schedule"]
    if any("listings" in c for c in calendars):
        rows = calendars[0].get("listings")
        if len(calendars) != 1 or not isinstance(rows, list) or not 1 <= len(rows) <= 7:
            problems.append("扫码速览限一页，收录 1–7 条")
        else:
            check_items(((2, item) for item in rows), True)
    check_items(((i, item) for i, item in enumerate(data["cards"], 1)
                 if item["role"] == "event"), False)
    return problems


def _esc(value):
    return html.escape(str(value), quote=True).replace("\n", "<br>")


def _date(item, compact=False):
    first = date.fromisoformat(item["start"])
    last = date.fromisoformat(item.get("end", item["start"]))
    value = first.strftime("%m.%d")
    if last != first:
        value += "–" + last.strftime("%d" if first.month == last.month else "%m.%d")
    if compact:
        return value
    days = "一二三四五六日"
    weekday = "周" + days[first.weekday()]
    if last != first:
        weekday += "至周" + days[last.weekday()]
    return f"{value} <small>{first.year} 年　{weekday}</small>"


def _qr(link):
    # Only the events edition requires qrcode. Never embed a tracking redirect.
    import qrcode
    code = qrcode.QRCode(box_size=6, border=4, error_correction=qrcode.constants.ERROR_CORRECT_M)
    code.add_data(link)
    buf = io.BytesIO()
    code.make_image().save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _header(brand, number, total):
    return (f'<header class="ev-head"><b class="cover-brand">{brand}</b>'
            f'<span>{SECTION}　 {number:02d} / {total:02d}</span></header>')


def _schedule(card, events, header, offset, first_detail):
    if "listings" in card:
        rows = []
        for item in card["listings"]:
            c = {k: _esc(v) for k,v in item.items()}
            rows.append(f'''<li><div><time>{_date(item, True)}</time><strong>{c['city']}</strong></div>
              <img class="ev-face" src="{c['image']}" alt="{c['speaker']}">
              <div class="ev-lines"><b>{c['short']}</b><span>{c['speaker']}　{c.get('slot','')}</span>
              <small>{c['where']}</small></div>
              <img class="ev-code" src="{_qr(item['url'])}" alt="通知二维码"></li>''')
        return f'''<section class="card ev ev-quick">{header}
          <h2>{len(rows)} 场速览 <small>长按对应二维码查看通知</small></h2>
          <ol>{''.join(rows)}</ol>
          <footer><img src="{_esc(card['image'])}" alt=""><span>{_esc(card['credit'])}</span>
          <b>校外旁听请先确认入校要求</b></footer></section>'''
    rows = []
    for i, item in enumerate(events):
        rows.append(f'''<li><time>{_date(item, True)}</time><b>{_esc(item["city"])}</b>
          <img src="{_esc(item["image"])}" alt=""><span>{_esc(item["short"])}<small>{_esc(item["speaker"])}</small></span>
          <em>P{first_detail+offset+i:02d}</em></li>''')
    return f'''<section class="card ev ev-schedule">{header}
      <h2>活动日程 <small>按日期查找 · 右滑看详情</small></h2>
      <ol>{''.join(rows)}</ol>
      <footer><img src="{_esc(card['image'])}" alt=""><span>{_esc(card['credit'])}</span>
      <b>各场详情页附原通知二维码</b></footer></section>'''


def _event(card, header):
    c = {k: _esc(v) for k,v in card.items()}
    if card.get("layout") == "forum":
        pic = f'<img src="{c["image"]}" alt="{c["credit"]}">'
        if "companion_image" in c:
            pic = f'<div class="ev-pair">{pic}<img src="{c["companion_image"]}" alt=""></div>'
        return f'''<section class="card ev ev-detail ev-forum">{header}
          <div class="ev-date"><time>{_date(card)}</time><strong>{c['city']}</strong></div>
          <div class="ev-title"><div>{c['organizer']}</div><h2>{c['headline']}</h2></div>
          <figure>{pic}<figcaption>{c['credit']}</figcaption></figure>
          <p class="ev-summary">{c['summary']}</p>
          <div class="ev-where"><div><b>{c['speaker_role']}</b><span>{c['speaker']}</span></div>
            <div><b>时间</b><span>{c['time']}</span></div>
            <div><b>地点</b><span>{c['venue']}</span></div></div>
          <footer><div><b>参会提示</b><p>{c['access']}</p></div>
            <div class="ev-notice"><img class="ev-code" src="{_qr(card['url'])}" alt="活动通知"><span>长按查看通知</span></div></footer>
        </section>'''
    compact = " ev-compact" if (len(card['headline']) > 15 or
                                len(card['summary']) > 73 or
                                "\n" in card['time'] or "\n" in card['venue']) else ""
    return f'''<section class="card ev ev-detail{compact}">{header}
      <div class="ev-date"><time>{_date(card)}</time><strong>{c['city']}</strong></div>
      <div class="ev-title"><div>{c['organizer']}</div><h2>{c['headline']}</h2></div>
      <figure><img src="{c['image']}" alt="{c['speaker']}"><div class="ev-bio">
        <small>{c['speaker_role']}</small><h3>{c['speaker']}</h3><p>{c['affiliation']}</p>
        <figcaption>{c['credit']}</figcaption></div></figure>
      <p class="ev-summary">{c['summary']}</p>
      <div class="ev-where"><div><b>时间</b><span>{c['time']}</span></div>
        <div><b>地点</b><span>{c['venue']}</span></div></div>
      <footer><div><b>到场提示</b><p>{c['access']}</p></div>
        <div class="ev-notice"><img src="{_qr(card['url'])}" alt="官方通知"><span>长按查看通知</span></div></footer>
    </section>'''


def build(data, css, cover, brand):
    cards = data["cards"]
    events = [c for c in cards if c['role'] == 'event']
    index_count = len(cards) - len(events) - 1
    group = math.ceil(len(events) / index_count)
    pages = [cover]
    for number, card in enumerate(cards[1:], 2):
        header = _header(brand, number, len(cards))
        if card["role"] == "schedule":
            offset = (number-2)*group
            pages.append(_schedule(card, events[offset:offset+group], header, offset, index_count+2))
        else:
            pages.append(_event(card, header))
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
    <title>{_esc(data['title'])}</title><style>{css}
    {STYLE.read_text(encoding='utf-8')}</style></head><body class="events">{''.join(pages)}</body></html>'''
