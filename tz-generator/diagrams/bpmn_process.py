"""
BPMN 2.0 XML генератор из YAML-описания процесса.

YAML-схема:
  bpmn_process:
    title: "Название процесса"
    lanes:
      - id: lane1
        name: "Дорожка 1"
        elements:
          - id: e1
            type: start            # start | end | task | gateway_x | gateway_p | note
            name: "Текст"
    flows:
      - from: e1
        to: e2
        label: "Условие"          # опционально, для шлюзов

Алгоритм авторазмещения:
  1. Строим граф из flows
  2. BFS от start-событий → присваиваем column (x-ранг)
  3. Каждый элемент занимает (lane_idx, column) → координаты в px
  4. Генерируем BPMN 2.0 XML с <BPMNShape> и <BPMNEdge>
"""

from __future__ import annotations
import re
from collections import defaultdict, deque
from typing import Any

# ─── Константы разметки (px) ────────────────────────────────────────────────
POOL_X         = 160   # левый край пула
POOL_Y         = 80    # верхний край пула
LANE_LABEL_W   = 30    # ширина полосы-метки дорожки (слева)
LANE_H         = 170   # высота одной дорожки
FIRST_COL_X    = 90    # смещение центра первой колонки от начала контента
COL_STEP       = 220   # шаг между центрами колонок
RIGHT_MARGIN   = 80    # запас справа

TASK_W, TASK_H = 130, 80
EVENT_D        = 36
GW_SIZE        = 50
NOTE_W, NOTE_H = 110, 60

LANE_CONTENT_X = POOL_X + LANE_LABEL_W   # = 190

# ─── Хелперы ────────────────────────────────────────────────────────────────

def slug(s: str) -> str:
    return re.sub(r'\W+', '_', s)


def el_size(etype: str) -> tuple[int, int]:
    if etype in ('start', 'end'):
        return EVENT_D, EVENT_D
    if etype.startswith('gateway'):
        return GW_SIZE, GW_SIZE
    if etype == 'note':
        return NOTE_W, NOTE_H
    return TASK_W, TASK_H  # task


def col_rank(elements: list[dict], flows: list[dict]) -> dict[str, int]:
    """
    BFS: присваивает каждому элементу колонку (x-ранг).
    Обрабатывает циклы (обратные дуги в BPMN-процессах):
    уже обработанные узлы не добавляются повторно в очередь.
    """
    ids = {e['id'] for e in elements}
    adj: dict[str, list[str]] = defaultdict(list)
    in_deg: dict[str, int] = defaultdict(int)

    for f in flows:
        src, tgt = f.get('from', ''), f.get('to', '')
        if src in ids and tgt in ids:
            adj[src].append(tgt)
            in_deg[tgt] += 1

    rank: dict[str, int] = {}
    processed: set[str] = set()
    queue: deque[str] = deque()

    # Стартуем от узлов без входящих дуг
    for e in elements:
        if in_deg[e['id']] == 0:
            rank[e['id']] = 0
            queue.append(e['id'])

    # Если граф — чистый цикл (нет источников), начинаем с первого элемента
    if not queue and elements:
        eid = elements[0]['id']
        rank[eid] = 0
        queue.append(eid)

    while queue:
        cur = queue.popleft()
        if cur in processed:
            continue
        processed.add(cur)
        cur_rank = rank.get(cur, 0)

        for nxt in adj[cur]:
            new_rank = cur_rank + 1
            # Обновляем ранг только если вырастает И узел ещё не обработан
            # (иначе обратная дуга создаёт бесконечный цикл)
            if nxt not in processed and (nxt not in rank or rank[nxt] < new_rank):
                rank[nxt] = new_rank
                queue.append(nxt)

    # Элементы не охваченные обходом
    for e in elements:
        if e['id'] not in rank:
            rank[e['id']] = 0
    return rank


def element_center(col: int, lane_idx: int) -> tuple[int, int]:
    cx = LANE_CONTENT_X + FIRST_COL_X + col * COL_STEP
    cy = POOL_Y + lane_idx * LANE_H + LANE_H // 2
    return cx, cy


def element_bounds(eid: str, col: int, lane_idx: int, etype: str) -> tuple[int, int, int, int]:
    cx, cy = element_center(col, lane_idx)
    w, h = el_size(etype)
    return cx - w // 2, cy - h // 2, w, h  # x, y, w, h


# ─── Генерация BPMN XML ──────────────────────────────────────────────────────

def generate_bpmn(spec: dict) -> str:
    title  = spec.get('title', 'Процесс')
    lanes  = spec.get('lanes', [])
    flows  = spec.get('flows', [])

    all_elements: list[dict] = []
    lane_of: dict[str, int] = {}       # id → lane index
    for li, lane in enumerate(lanes):
        for el in lane.get('elements', []):
            all_elements.append(el)
            lane_of[el['id']] = li

    ranks = col_rank(all_elements, flows)
    max_col = max(ranks.values(), default=0)

    pool_w = LANE_LABEL_W + FIRST_COL_X + max_col * COL_STEP + TASK_W // 2 + RIGHT_MARGIN
    pool_h = len(lanes) * LANE_H

    # ── Строим XML ─────────────────────────────────────────────────────────
    lines: list[str] = []

    def x(s: str, indent: int = 0):
        lines.append('  ' * indent + s)

    x('<?xml version="1.0" encoding="UTF-8"?>')
    x('<bpmn:definitions')
    x('  xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL"')
    x('  xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"')
    x('  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"')
    x('  xmlns:di="http://www.omg.org/spec/DD/20100524/DI"')
    x('  id="Definitions_1"')
    x('  targetNamespace="http://bpmn.io/schema/bpmn">')
    x('')

    # ── Collaboration ──────────────────────────────────────────────────────
    x('  <bpmn:collaboration id="Collab_1">')
    x(f'    <bpmn:participant id="Participant_1" name="{title}" processRef="Process_1"/>')
    x('  </bpmn:collaboration>')
    x('')

    # ── Process ────────────────────────────────────────────────────────────
    x('  <bpmn:process id="Process_1" isExecutable="false">')
    x('    <bpmn:laneSet id="LaneSet_1">')
    for li, lane in enumerate(lanes):
        x(f'      <bpmn:lane id="{lane["id"]}" name="{lane["name"]}">')
        for el in lane.get('elements', []):
            x(f'        <bpmn:flowNodeRef>{el["id"]}</bpmn:flowNodeRef>')
        x('      </bpmn:lane>')
    x('    </bpmn:laneSet>')
    x('')

    # Элементы процесса
    for el in all_elements:
        eid   = el['id']
        etype = el.get('type', 'task')
        name  = el.get('name', '')
        name_attr = f' name="{name}"' if name else ''

        if etype == 'start':
            x(f'    <bpmn:startEvent id="{eid}"{name_attr}/>')
        elif etype == 'end':
            x(f'    <bpmn:endEvent id="{eid}"{name_attr}/>')
        elif etype == 'gateway_x':
            x(f'    <bpmn:exclusiveGateway id="{eid}"{name_attr} gatewayDirection="Diverging"/>')
        elif etype == 'gateway_p':
            x(f'    <bpmn:parallelGateway id="{eid}"{name_attr} gatewayDirection="Diverging"/>')
        elif etype == 'note':
            # Аннотация — используем task с marker, стилизуется через CSS
            x(f'    <bpmn:task id="{eid}"{name_attr}/>')
        else:
            x(f'    <bpmn:task id="{eid}"{name_attr}/>')

    x('')

    # Потоки
    for fi, flow in enumerate(flows):
        fid   = f'Flow_{fi+1}'
        label = flow.get('label', '')
        name_attr = f' name="{label}"' if label else ''
        x(f'    <bpmn:sequenceFlow id="{fid}" sourceRef="{flow["from"]}" targetRef="{flow["to"]}"{name_attr}/>')

    x('  </bpmn:process>')
    x('')

    # ── BPMNDiagram ────────────────────────────────────────────────────────
    x('  <bpmndi:BPMNDiagram id="BPMNDiagram_1">')
    x('    <bpmndi:BPMNPlane id="BPMNPlane_1" bpmnElement="Collab_1">')

    # Participant (outer pool)
    x(f'      <bpmndi:BPMNShape id="Participant_1_di" bpmnElement="Participant_1" isHorizontal="true">')
    x(f'        <dc:Bounds x="{POOL_X}" y="{POOL_Y}" width="{pool_w}" height="{pool_h}"/>')
    x(f'      </bpmndi:BPMNShape>')

    # Lanes
    for li, lane in enumerate(lanes):
        lx = POOL_X + LANE_LABEL_W   # content area starts after pool label (30px) but lane shape is full width
        # Actually lane shape x starts at POOL_X + label_offset_of_pool
        # For a pool with a left label of 30px, lanes start at POOL_X + 30
        ly = POOL_Y + li * LANE_H
        lw = pool_w - LANE_LABEL_W
        x(f'      <bpmndi:BPMNShape id="{lane["id"]}_di" bpmnElement="{lane["id"]}" isHorizontal="true">')
        x(f'        <dc:Bounds x="{POOL_X + LANE_LABEL_W}" y="{ly}" width="{lw}" height="{LANE_H}"/>')
        x(f'      </bpmndi:BPMNShape>')

    # Elements
    for el in all_elements:
        eid   = el['id']
        etype = el.get('type', 'task')
        li    = lane_of.get(eid, 0)
        col   = ranks.get(eid, 0)
        ex, ey, ew, eh = element_bounds(eid, col, li, etype)

        x(f'      <bpmndi:BPMNShape id="{eid}_di" bpmnElement="{eid}">')
        x(f'        <dc:Bounds x="{ex}" y="{ey}" width="{ew}" height="{eh}"/>')
        if etype in ('start', 'end', 'gateway_x', 'gateway_p') and el.get('name'):
            x(f'        <bpmndi:BPMNLabel/>')
        x(f'      </bpmndi:BPMNShape>')

    # Flows (edges)
    for fi, flow in enumerate(flows):
        fid    = f'Flow_{fi+1}'
        src_id = flow['from']
        tgt_id = flow['to']
        if src_id not in ranks or tgt_id not in ranks:
            continue

        src_li  = lane_of.get(src_id, 0)
        tgt_li  = lane_of.get(tgt_id, 0)
        src_col = ranks[src_id]
        tgt_col = ranks[tgt_id]

        sx, sy = element_center(src_col, src_li)
        tx, ty = element_center(tgt_col, tgt_li)

        src_w, src_h = el_size(all_elements[next(i for i, e in enumerate(all_elements) if e['id'] == src_id)].get('type', 'task'))
        tgt_w, _     = el_size(all_elements[next(i for i, e in enumerate(all_elements) if e['id'] == tgt_id)].get('type', 'task'))

        # Исходящая точка: правый край источника
        wp_sx = sx + src_w // 2
        wp_sy = sy
        # Входящая точка: левый край цели
        wp_tx = tx - tgt_w // 2
        wp_ty = ty

        label = flow.get('label', '')
        name_attr = f' name="{label}"' if label else ''

        x(f'      <bpmndi:BPMNEdge id="{fid}_di" bpmnElement="{fid}"{name_attr}>')
        if src_li == tgt_li:
            # Один уровень — прямая линия
            x(f'        <di:waypoint x="{wp_sx}" y="{wp_sy}"/>')
            x(f'        <di:waypoint x="{wp_tx}" y="{wp_ty}"/>')
        else:
            # Разные дорожки — ломаная
            mid_x = (wp_sx + wp_tx) // 2
            x(f'        <di:waypoint x="{wp_sx}" y="{wp_sy}"/>')
            x(f'        <di:waypoint x="{mid_x}" y="{wp_sy}"/>')
            x(f'        <di:waypoint x="{mid_x}" y="{wp_ty}"/>')
            x(f'        <di:waypoint x="{wp_tx}" y="{wp_ty}"/>')
        if label:
            x(f'        <bpmndi:BPMNLabel/>')
        x(f'      </bpmndi:BPMNEdge>')

    x('    </bpmndi:BPMNPlane>')
    x('  </bpmndi:BPMNDiagram>')
    x('</bpmn:definitions>')

    return '\n'.join(lines)
