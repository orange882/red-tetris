from flask import Blueprint, request
from db import Database
from utils.auth import login_required, roles_required
from utils.response import ok, bad_request, not_found, conflict

category_api = Blueprint("category_api", __name__, url_prefix="/api/category")


@category_api.route("", methods=["GET"])
def list_categories():
    categories = Database.execute_query(
        "SELECT * FROM trade_category ORDER BY sort_order"
    )
    all_subs = Database.execute_query(
        "SELECT * FROM trade_sub_category ORDER BY sort_order"
    )
    sub_map = {}
    for sub in all_subs:
        sub_map.setdefault(sub["category_id"], []).append(sub)
    for cat in categories:
        cat["children"] = sub_map.get(cat["id"], [])
    return ok(data=categories)


@category_api.route("", methods=["POST"])
@login_required
@roles_required([1])
def add_category():
    data = request.json or {}
    name = (data.get("name") or "").strip()
    if not name:
        return bad_request("分类名不能为空")

    existing = Database.execute_query_one(
        "SELECT id FROM trade_category WHERE name=%s", (name,)
    )
    if existing:
        return conflict("分类名已存在")

    Database.execute_update(
        "INSERT INTO trade_category (name) VALUES (%s)", (name,)
    )
    return ok("添加成功")


@category_api.route("/<int:cat_id>/sub", methods=["POST"])
@login_required
@roles_required([1])
def add_sub_category(cat_id):
    data = request.json or {}
    name = (data.get("name") or "").strip()
    if not name:
        return bad_request("分类名不能为空")

    parent = Database.execute_query_one(
        "SELECT id FROM trade_category WHERE id=%s", (cat_id,)
    )
    if not parent:
        return not_found("一级分类不存在")

    Database.execute_update(
        "INSERT INTO trade_sub_category (category_id, name) VALUES (%s, %s)",
        (cat_id, name)
    )
    return ok("添加成功")


@category_api.route("/<int:cat_id>", methods=["PUT"])
@login_required
@roles_required([1])
def update_category(cat_id):
    data = request.json or {}
    name = (data.get("name") or "").strip()
    if not name:
        return bad_request("分类名不能为空")

    row = Database.execute_query_one(
        "SELECT id FROM trade_category WHERE id=%s", (cat_id,)
    )
    if row:
        Database.execute_update(
            "UPDATE trade_category SET name=%s WHERE id=%s", (name, cat_id)
        )
        return ok("修改成功")

    sub = Database.execute_query_one(
        "SELECT id FROM trade_sub_category WHERE id=%s", (cat_id,)
    )
    if sub:
        Database.execute_update(
            "UPDATE trade_sub_category SET name=%s WHERE id=%s", (name, cat_id)
        )
        return ok("修改成功")

    return not_found("分类不存在")


@category_api.route("/<int:cat_id>", methods=["DELETE"])
@login_required
@roles_required([1])
def delete_category(cat_id):
    row = Database.execute_query_one(
        "SELECT id FROM trade_category WHERE id=%s", (cat_id,)
    )
    if row:
        goods_count = Database.execute_query_one(
            """SELECT COUNT(*) as cnt FROM trade_goods
               WHERE sub_category_id IN (SELECT id FROM trade_sub_category WHERE category_id=%s)""",
            (cat_id,)
        )
        if goods_count and goods_count["cnt"] > 0:
            return conflict("该分类下有商品，无法删除")
        Database.execute_update("DELETE FROM trade_category WHERE id=%s", (cat_id,))
        return ok("删除成功")

    sub = Database.execute_query_one(
        "SELECT id FROM trade_sub_category WHERE id=%s", (cat_id,)
    )
    if sub:
        goods_count = Database.execute_query_one(
            "SELECT COUNT(*) as cnt FROM trade_goods WHERE sub_category_id=%s",
            (cat_id,)
        )
        if goods_count and goods_count["cnt"] > 0:
            return conflict("该分类下有商品，无法删除")
        Database.execute_update("DELETE FROM trade_sub_category WHERE id=%s", (cat_id,))
        return ok("删除成功")

    return not_found("分类不存在")