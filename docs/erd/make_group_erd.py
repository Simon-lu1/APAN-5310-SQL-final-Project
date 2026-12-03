"""Group 5 ER diagram in the Lucidchart style of the shared example:
gray header, three columns (constraints | column | type), orthogonal lines,
crow's foot ends attached to the key rows."""
from html import escape
from PIL import ImageFont

FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FS, HFS = 13.5, 18
f_row = ImageFont.truetype(FONT, 27)          # measured at 2x for accuracy
HH, RH, PAD = 36, 30, 10

def tw(s):  # text width in px at FS
    return f_row.getlength(s) / 2 * (FS / 13.5)

NN = "NOT NULL"
T = {
 # ---------------- Part 1: Store & master data ----------------
 "zip_code": [("PK", "zip_code_id", "INT"),
              ("UNIQUE, NOT NULL, CHECK (5 digits)", "zip", "CHAR(5)"),
              (NN, "city", "VARCHAR(60)"),
              ("NOT NULL, CHECK (2 capital letters)", "state", "CHAR(2)")],
 "store": [("PK", "store_id", "INT"),
           ("UNIQUE, NOT NULL", "store_name", "VARCHAR(80)"),
           ("", "street_address", "VARCHAR(120)"),
           ("FK, NOT NULL", "zip_code_id", "INT"),
           (NN, "region", "VARCHAR(50)"),
           ("NOT NULL, CHECK (size_sqm > 0)", "size_sqm", "NUMERIC(10,2)"),
           (NN, "opened_date", "DATE")],
 "category": [("PK", "category_id", "INT"),
              ("UNIQUE, NOT NULL", "category_name", "VARCHAR(40)")],
 "supplier": [("PK", "supplier_id", "INT"),
              ("UNIQUE, NOT NULL", "supplier_name", "VARCHAR(100)"),
              ("", "contact_name", "VARCHAR(80)"),
              ("", "contact_phone", "VARCHAR(20)"),
              ("NOT NULL, CHECK (lead_time_days >= 0)", "lead_time_days", "SMALLINT")],
 "product": [("PK", "product_id", "INT"),
             ("UNIQUE, NOT NULL, CHECK (valid GTIN-13)", "gtin", "CHAR(13)"),
             (NN, "product_name", "VARCHAR(100)"),
             ("FK, NOT NULL", "category_id", "INT"),
             ("FK, NOT NULL", "supplier_id", "INT"),
             ("NOT NULL, CHECK (unit IN ('count','kg','liter'))", "unit", "VARCHAR(10)"),
             ("", "family", "VARCHAR(40)"),
             ("CHECK (size > 0, needs a family)", "size", "NUMERIC(10,2)"),
             ("NOT NULL, CHECK (unit_price > 0)", "unit_price", "NUMERIC(8,2)"),
             ("NOT NULL, CHECK (base_demand >= 0)", "base_demand", "NUMERIC(10,2)"),
             ("NOT NULL, CHECK (shelf_life_days > 0)", "shelf_life_days", "SMALLINT"),
             ("CHECK (unit_weight_kg > 0)", "unit_weight_kg", "NUMERIC(10,2)"),
             ("CHECK (case_pack > 0)", "case_pack", "SMALLINT"),
             ("CHECK (case_length_cm > 0)", "case_length_cm", "NUMERIC(5,1)"),
             ("CHECK (case_width_cm > 0)", "case_width_cm", "NUMERIC(5,1)"),
             ("CHECK (case_height_cm > 0)", "case_height_cm", "NUMERIC(5,1)")],
 "planogram": [("PK, FK, NOT NULL", "store_id", "INT"),
               ("PK, FK, NOT NULL", "product_id", "INT"),
               ("NOT NULL, CHECK (shelf_volume_l > 0)", "shelf_volume_l", "NUMERIC(10,2)")],
 # ---------------- Part 2: Sales & demand ----------------
 "daily_sales": [("PK, NOT NULL", "sale_date", "DATE"),
                 ("PK, FK, NOT NULL", "store_id", "INT"),
                 ("PK, FK, NOT NULL", "product_id", "INT"),
                 (NN, "quantity", "NUMERIC(10,2)")],
 "promotion": [("PK, NOT NULL", "promo_date", "DATE"),
               ("PK, FK, NOT NULL", "product_id", "INT"),
               (NN, "promo_price", "NUMERIC(8,2)")],
 # ---------------- Part 3: Inventory & stock ----------------
 "inventory_movement": [("PK", "movement_id", "BIGINT"),
                        ("FK, NOT NULL", "store_id", "INT"),
                        ("FK, NOT NULL", "product_id", "INT"),
                        (NN, "movement_at", "TIMESTAMP"),
                        (NN, "movement_type", "VARCHAR(20)"),
                        (NN, "quantity_change", "NUMERIC(12,4)"),
                        ("FK", "delivery_id", "INT"),
                        ("", "notes", "TEXT")],
 "stock_count": [("PK, NOT NULL", "count_date", "DATE"),
                 ("PK, FK, NOT NULL", "store_id", "INT"),
                 ("PK, FK, NOT NULL", "product_id", "INT"),
                 (NN, "counted_qty", "NUMERIC(12,4)"),
                 ("FK", "employee_id", "INT")],
 "stock_audit": [("PK, NOT NULL", "audit_date", "DATE"),
                 ("PK, FK, NOT NULL", "store_id", "INT"),
                 ("PK, FK, NOT NULL", "product_id", "INT"),
                 (NN, "counted_qty", "NUMERIC(12,4)"),
                 (NN, "audited_qty", "NUMERIC(12,4)")],
 "inventory_snapshot": [("PK, NOT NULL", "snapshot_date", "DATE"),
                        ("PK, FK, NOT NULL", "store_id", "INT"),
                        ("PK, FK, NOT NULL", "product_id", "INT"),
                        (NN, "on_hand_system", "NUMERIC(12,4)")],
 # ---------------- Part 4: Delivery & stockout ----------------
 "purchase_order": [("PK", "purchase_order_id", "INT"),
                    ("FK, NOT NULL, UNIQUE (supplier_id, store_id, order_date)", "supplier_id", "INT"),
                    ("FK, NOT NULL", "store_id", "INT"),
                    (NN, "order_date", "DATE")],
 "delivery": [("PK", "delivery_id", "INT"),
              ("FK, NOT NULL, UNIQUE (purchase_order_id, product_id)", "purchase_order_id", "INT"),
              ("FK, NOT NULL", "product_id", "INT"),
              (NN, "quantity", "NUMERIC(10,2)"),
              ("FK, NOT NULL", "employee_id", "INT"),
              (NN, "received_at", "TIMESTAMP"),
              (NN, "entered_at", "TIMESTAMP")],
 "employee": [("PK", "employee_id", "INT"),
              ("UNIQUE, NOT NULL", "employee_code", "CHAR(4)"),
              ("FK, NOT NULL", "store_id", "INT")],
 "oos_report": [("PK", "oos_report_id", "INT"),
                ("FK, NOT NULL, UNIQUE (store_id, product_id, reported_at)", "store_id", "INT"),
                ("FK, NOT NULL", "product_id", "INT"),
                (NN, "reported_at", "TIMESTAMP")],
}

# ---------------- table geometry ----------------
CWID = {t: [max(tw(r[i]) for r in rows) + 2 * PAD + 6 for i in range(3)] for t, rows in T.items()}
for t in CWID:   # keep a minimum width for the column-name column so tables look uniform
    CWID[t][1] = max(CWID[t][1], 120)
    CWID[t][2] = max(CWID[t][2], 112)
W = {t: sum(c) for t, c in CWID.items()}
H = {t: HH + RH * len(rows) for t, rows in T.items()}
POS = {}

def ry(t, col):
    i = [r[1] for r in T[t]].index(col)
    return POS[t][1] + HH + i * RH + RH / 2
L = lambda t: POS[t][0]
R = lambda t: POS[t][0] + W[t]
CX = lambda t: POS[t][0] + W[t] / 2
TOP = lambda t: POS[t][1]
BOT = lambda t: POS[t][1] + H[t]

# ---------------- layout ----------------
MID = ["purchase_order", "delivery", "inventory_movement", "employee", "stock_count",
       "stock_audit", "inventory_snapshot", "daily_sales", "planogram", "oos_report"]
VGAP_LINK, VGAP = 74, 44          # bigger gap where a vertical connector sits
VLINK = {("purchase_order", "delivery"), ("delivery", "inventory_movement"),
         ("employee", "stock_count"), ("planogram", "oos_report")}

x_zip = 40
x_store = x_zip + W["zip_code"] + 110
mid_w = max(W[t] for t in MID)
x_mid_c = x_store + W["store"] + 270 + mid_w / 2          # centre line of the middle column
y = 110
for i, t in enumerate(MID):
    POS[t] = (x_mid_c - W[t] / 2, y)
    if i + 1 < len(MID):
        y += H[t] + (VGAP_LINK if (t, MID[i + 1]) in VLINK else VGAP)
mid_left = min(L(t) for t in MID)
mid_right = max(R(t) for t in MID)

POS["store"] = (x_store, TOP("inventory_movement") + 40)
POS["zip_code"] = (x_zip, 0)
POS["zip_code"] = (x_zip, ry("store", "zip_code_id") - HH - RH / 2)

x_prod = mid_right + 230
POS["product"] = (x_prod, TOP("delivery"))
POS["promotion"] = (CX("product") - W["promotion"] / 2, BOT("product") + VGAP_LINK)
x_col5 = R("product") + 150
POS["supplier"] = (x_col5, ry("product", "supplier_id") - HH - RH / 2)
POS["category"] = (x_col5, TOP("supplier") - 80 - H["category"])

# channels
xs = mid_left - 90          # store bus
x_emp = mid_left - 30       # employee -> delivery
xb = mid_right + 100        # product bus
x_sup = mid_right + 150     # supplier -> purchase_order (down leg)
x_cat = R("product") + 75   # category -> product
y_top = 55                  # supplier -> purchase_order (top leg)
x_sup_r = x_col5 + max(W["supplier"], W["category"]) + 55

# ---------------- connections ----------------
# each: (group, points, parent_end, child_end); ends = (x, y, dx, dy, kind)
CONN = []
def hconn(group, pts, p_kind="one", c_kind="many"):
    (x0, y0), (x1, y1), (xa, ya), (xb_, yb) = pts[0], pts[1], pts[-2], pts[-1]
    dp = ((x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0))
    dc = ((xa > xb_) - (xa < xb_), (ya > yb) - (ya < yb))
    CONN.append((group, pts, (x0, y0, *dp, p_kind), (xb_, yb, *dc, c_kind)))

# Part 1
hconn("zip", [(R("zip_code"), ry("zip_code", "zip_code_id")), (L("store"), ry("store", "zip_code_id"))])
yc = ry("category", "category_id")
hconn("cat", [(L("category"), yc), (x_cat, yc), (x_cat, ry("product", "category_id")), (R("product"), ry("product", "category_id"))])
hconn("sup", [(L("supplier"), ry("supplier", "supplier_id")), (R("product"), ry("product", "supplier_id"))])
ys = ry("supplier", "supplier_id")
hconn("sup_po", [(R("supplier"), ys), (x_sup_r, ys), (x_sup_r, y_top), (x_sup, y_top),
                 (x_sup, ry("purchase_order", "supplier_id")), (R("purchase_order"), ry("purchase_order", "supplier_id"))])
# store -> 8 tables, each on its own lane (no shared trunk, no crossings)
# purchase_order (above the store) leaves from the top edge.
x_po = R("store") - 40
hconn("store_po", [(x_po, TOP("store")), (x_po, ry("purchase_order", "store_id")),
                   (L("purchase_order"), ry("purchase_order", "store_id"))])
# inventory_movement is level with the store: a straight line.
hconn("store_im", [(R("store"), ry("inventory_movement", "store_id")),
                   (L("inventory_movement"), ry("inventory_movement", "store_id"))])
# tables below: the lower the exit, the closer its lane to the store and the
# farther its table, so the lines nest without crossing.
below = ["employee", "stock_count", "stock_audit", "inventory_snapshot", "daily_sales", "planogram"]
for i, t in enumerate(below):
    ye_ = TOP("store") + HH + (i + 1) * RH + RH / 2            # rows 2..7 of store
    xl = R("store") + 30 + (len(below) - 1 - i) * 30
    hconn("store_" + t, [(R("store"), ye_), (xl, ye_), (xl, ry(t, "store_id")), (L(t), ry(t, "store_id"))])
# product -> 7 tables, same idea on the right side
hconn("prod_delivery", [(L("product"), ry("delivery", "product_id")), (R("delivery"), ry("delivery", "product_id"))])
pbelow = ["inventory_movement", "stock_count", "stock_audit", "inventory_snapshot", "daily_sales", "planogram"]
for i, t in enumerate(pbelow):
    ye_ = TOP("product") + HH + (5 + 2 * i) * RH + RH / 2       # every other row from row 6
    xl = mid_right + 50 + i * 25
    hconn("prod_" + t, [(L("product"), ye_), (xl, ye_), (xl, ry(t, "product_id")), (R(t), ry(t, "product_id"))])
# employee -> delivery (left side)
ye = ry("employee", "employee_id")
hconn("emp_del", [(L("employee"), ye), (x_emp, ye), (x_emp, ry("delivery", "employee_id")), (L("delivery"), ry("delivery", "employee_id"))])

# vertical connectors between stacked tables (parent above child)
def vconn(group, parent, child, p_kind="one", x=None):
    x = x if x is not None else min(CX(parent), CX(child))
    CONN.append((group, [(x, BOT(parent)), (x, TOP(child))], (x, BOT(parent), 0, 1, p_kind), (x, TOP(child), 0, -1, "many")))
vconn("po_del", "purchase_order", "delivery")
vconn("del_im", "delivery", "inventory_movement", p_kind="zero_one")    # delivery_id is optional
vconn("emp_sc", "employee", "stock_count", p_kind="zero_one")           # employee_id is optional
vconn("plan_oos", "planogram", "oos_report")                           # composite FK (store_id, product_id)
vconn("prod_promo", "product", "promotion")

# ---------------- drawing ----------------
o = []
LS = 'stroke="#222" stroke-width="1.6" fill="none"'

def segments(pts):
    return [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]

# crossings: a horizontal segment hops over a vertical segment of another group
verts = [(g, a[0], min(a[1], b[1]), max(a[1], b[1])) for g, pts, *_ in CONN
         for a, b in segments(pts) if a[0] == b[0]]

HOP = 6
def path_d(group, pts):
    d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (x0, y0), (x1, y1) in segments(pts):
        if y0 == y1 and x0 != x1:
            lo, hi = min(x0, x1), max(x0, x1)
            hops = sorted({vx for g, vx, v0, v1 in verts if g != group and lo + 8 < vx < hi - 8 and v0 + 2 < y0 < v1 - 2},
                          reverse=x1 < x0)
            s = 1 if x1 > x0 else -1
            for hx in hops:
                d += f" L {hx - s * HOP:.1f} {y0:.1f} A {HOP} {HOP} 0 0 {1 if s > 0 else 0} {hx + s * HOP:.1f} {y0:.1f}"
        d += f" L {x1:.1f} {y1:.1f}"
    return d

def marker(x, y, dx, dy, kind):
    px, py = -dy, dx        # perpendicular
    at = lambda k, p=0: (x + dx * k + px * p, y + dy * k + py * p)
    def tick(k):
        (a, b), (c, e) = at(k, -8), at(k, 8)
        o.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{e:.1f}" {LS}/>')
    def circ(k):
        cx, cy = at(k)
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6.5" stroke="#222" stroke-width="1.6" fill="white"/>')
    if kind == "one":
        tick(10); tick(18)
    elif kind == "zero_one":
        tick(10); circ(22)
    elif kind == "many":
        fx, fy = at(16)
        for p in (-8, 8):
            ex, ey = at(0, p)
            o.append(f'<line x1="{fx:.1f}" y1="{fy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" {LS}/>')
        circ(23)

for g, pts, pe, ce in CONN:
    o.append(f'<path d="{path_d(g, pts)}" {LS}/>')
drawn = set()
for g, pts, pe, ce in CONN:
    for e in (pe, ce):
        key = tuple(round(v, 1) for v in e[:4]) + (e[4],)
        if key not in drawn:
            drawn.add(key); marker(*e)

for name, rows in T.items():
    x, y0 = POS[name]
    w, h = W[name], H[name]
    c1, c2, _ = CWID[name]
    o.append(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h}" fill="white" stroke="#8a8a8a"/>')
    o.append(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{HH}" fill="#d3d3d3" stroke="#6a6a6a"/>')
    o.append(f'<text x="{x + w / 2:.1f}" y="{y0 + HH / 2 + 6:.1f}" text-anchor="middle" font-size="{HFS}">{name}</text>')
    for i, row in enumerate(rows):
        yy = y0 + HH + i * RH
        if i:
            o.append(f'<line x1="{x:.1f}" y1="{yy:.1f}" x2="{x + w:.1f}" y2="{yy:.1f}" stroke="#bdbdbd"/>')
        for tx, val in ((x + PAD, row[0]), (x + c1 + PAD, row[1]), (x + c1 + c2 + PAD, row[2])):
            o.append(f'<text x="{tx:.1f}" y="{yy + RH / 2 + 5:.1f}" font-size="{FS}">{escape(val)}</text>')
    for vx in (x + c1, x + c1 + c2):
        o.append(f'<line x1="{vx:.1f}" y1="{y0 + HH:.1f}" x2="{vx:.1f}" y2="{y0 + h:.1f}" stroke="#bdbdbd"/>')

WD = max(max(R(t) for t in T), x_sup_r) + 40
HT = max(BOT(t) for t in T) + 40
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WD:.0f}" height="{HT:.0f}" viewBox="0 0 {WD:.0f} {HT:.0f}" '
       f'font-family="Liberation Sans, Arial, Helvetica, sans-serif" fill="#111">'
       f'<rect width="100%" height="100%" fill="white"/>' + "".join(o) + "</svg>")
open("ABC_Foodmart_ERD.svg", "w").write(svg)
hops = sum(path_d(g, pts).count(" A ") for g, pts, *_ in CONN)
print("hops (bridged crossings):", hops)
print("canvas", round(WD), "x", round(HT), "| tables", len(T), "| connections", len(CONN))
