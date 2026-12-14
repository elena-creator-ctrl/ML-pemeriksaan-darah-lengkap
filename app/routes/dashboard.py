from datetime import date

from flask import Blueprint, jsonify, redirect, render_template, request, url_for

from ..db import query
from ..services import age_of, greeting

bp = Blueprint("dashboard", __name__)


def today_like():
    return date.today().isoformat() + "%"


@bp.route("/")
def index():
    n = lambda where, *a: query(f"SELECT COUNT(*) c FROM lab_order WHERE {where}", a, one=True)["c"]
    alur = {"order": n("tgl_order LIKE ? AND status!='batal'", today_like()),
            "sampel": n("status IN ('menunggu','dipanggil')"),
            "input": n("status IN ('sampel_diambil','diperiksa')"),
            "validasi": n("status='validasi1'")}
    kritis = query("""SELECT o.id, p.nama pasien, GROUP_CONCAT(tp.nama || ' ' || r.nilai, ', ') rincian
                      FROM lab_order o JOIN patient p ON p.id=o.patient_id JOIN order_result r ON r.order_id=o.id
                      JOIN test_parameter tp ON tp.id=r.parameter_id
                      WHERE r.flag IN ('HH','LL') AND o.status IN ('diperiksa','validasi1') GROUP BY o.id ORDER BY o.id""")
    tugas = query("""SELECT o.*, p.nama pasien FROM lab_order o JOIN patient p ON p.id=o.patient_id
                     WHERE o.status NOT IN ('selesai','batal') ORDER BY (o.prioritas='stat') DESC, o.tgl_order LIMIT 6""")
    return render_template("dashboard.html", alur=alur, kritis=kritis, tugas=tugas, salam=greeting())


@bp.route("/search")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return redirect(url_for("dashboard.index"))
    hit = query("""SELECT o.id FROM lab_order o LEFT JOIN specimen s ON s.order_id=o.id
                   WHERE o.no_order=? OR s.kode=? LIMIT 1""", (q, q), one=True)
    if hit:
        return redirect(url_for("orders.detail", oid=hit["id"]))
    like = f"%{q}%"
    pasien = query("""SELECT * FROM patient WHERE nama LIKE ? OR no_rm LIKE ? OR nik LIKE ? OR no_hp LIKE ?
                      ORDER BY nama LIMIT 15""", (like,) * 4)
    orders = query("""SELECT o.id, o.no_order, o.kode_antrian, o.status, o.tgl_order, p.nama pasien, p.no_rm
                      FROM lab_order o JOIN patient p ON p.id=o.patient_id
                      WHERE o.no_order LIKE ? OR o.kode_antrian LIKE ? OR p.nama LIKE ? OR p.no_rm LIKE ?
                      ORDER BY o.tgl_order DESC LIMIT 15""", (like,) * 4)
    tests = query("SELECT * FROM lab_test WHERE nama LIKE ? OR kode LIKE ? ORDER BY nama LIMIT 10", (like, like))
    return render_template("search.html", q=q, pasien=pasien, orders=orders, tests=tests)


@bp.route("/api/patients")
def api_patients():
    q = request.args.get("q", "").strip()
    rows = query("""SELECT id, no_rm, nik, nama, jenis_kelamin, tgl_lahir, penjamin FROM patient
                    WHERE nama LIKE ? OR no_rm LIKE ? OR nik LIKE ? ORDER BY nama LIMIT 8""", (f"%{q}%",) * 3)
    return jsonify([{**dict(r), "umur": age_of(r["tgl_lahir"])} for r in rows])
