from flask_jwt_extended.view_decorators import jwt_required
from flask import Blueprint,request,jsonify
import validators
from src.constants.http_status_codes import HTTP_204_NO_CONTENT,HTTP_200_OK,HTTP_201_CREATED,HTTP_400_BAD_REQUEST,HTTP_409_CONFLICT,HTTP_404_NOT_FOUND
from src.database import Bookmark,db
from flask_jwt_extended import get_jwt_identity
bookmarks = Blueprint("bookmarks",__name__,url_prefix="/api/v1/bookmarks")

@bookmarks.post("/")
@jwt_required()
def create_bookmark():
    body=request.get_json().get('body','')
    url=request.get_json().get('url','')
    current_user = get_jwt_identity()
    if not validators.url(url):
        return jsonify({
            'error':'Enter a valid url'
        }),HTTP_400_BAD_REQUEST
    
    if Bookmark.query.filter_by(url).first():
        return jsonify({
            'error':'URL already exists'
        }),HTTP_409_CONFLICT
    
    bookmark=Bookmark(url=url,body=body,user_id=current_user)
    db.session.add(bookmark)
    db.session.commit()
    
    return jsonify({
        'id':bookmark.id,
        'url':bookmark.url,
        'short_url':bookmark.short_url,
        'visits':bookmark.visits,
        'body':bookmark.body
    }),HTTP_201_CREATED
    
@bookmarks.get("/")
@jwt_required()
def get_all_bookmarks():
    current_user = get_jwt_identity()
    page = request.args.get('page',1,type=int)
    per_page = request.args.get('per_page',5,type=int)
    
    bookmarks = Bookmark.query.filter_by(user_id=current_user).paginate(page=page,per_page=per_page)
    data = []
    
    for item in bookmarks:
        data.append({
        'id':item.id,
        'url':item.url,
        'short_url':item.short_url,
        'visits':item.visits,
        'body':item.body 
        })
    
    meta={
        "page":bookmarks.page,
        "pages":bookmarks.pages,
        "total_count":bookmarks.total,
        "prev_page":bookmarks.prev_num,
        "next_page":bookmarks.next_num,
        "has_next":bookmarks.has_next,
        "has_prev":bookmarks.has_prev
    }
    
    return jsonify({
        'data':data,
        "meta":meta
    }),HTTP_200_OK
    
@bookmarks.get("/<int:id>")
@jwt_required()
def get_bookmark(id):
    current_user = get_jwt_identity()
    
    bookmark = Bookmark.query.filter_by(user_id=current_user,id=id)
    
    if not bookmark : 
        return jsonify({'message':"Item not found"}),HTTP_404_NOT_FOUND
    
    jsonify({
        'id':bookmark.id,
        'url':bookmark.url,
        'short_url':bookmark.short_url,
        'visits':bookmark.visits,
        'body':bookmark.body 
        }),HTTP_200_OK
    

@bookmarks.patch("/<int:id>")
@jwt_required()
def edit_bookmark(id):
    current_user = get_jwt_identity()
    url = request.get_json().get("url",'')
    body = request.get_json().get("body",'')
    
    
    bookmark = Bookmark.query.filter_by(user_id=current_user,id=id)
    
    if not bookmark : 
        return jsonify({'message':"Item not found"}),HTTP_404_NOT_FOUND
    
    
    if not validators.url(url):
        return jsonify({
            'error':'Enter a valid url'
        }),HTTP_400_BAD_REQUEST
    
    if Bookmark.query.filter_by(url).first():
        return jsonify({
            'error':'URL already exists'
        }),HTTP_409_CONFLICT
        
    bookmark.url=url
    bookmark.body=body
    db.session.commit()
    jsonify({
        'id':bookmark.id,
        'url':bookmark.url,
        'short_url':bookmark.short_url,
        'visits':bookmark.visits,
        'body':bookmark.body 
        }),HTTP_201_CREATED


@bookmarks.delete("/<int:id>")
@jwt_required()
def delete_bookmark(id):
    current_user = get_jwt_identity()
    bookmark = Bookmark.query.filter_by(user_id=current_user,id=id)
    
    if not bookmark : 
        return jsonify({'message':"Item not found"}),HTTP_404_NOT_FOUND
    
    db.session.delete(bookmark)
    db.session.commit()
    jsonify({
        }),HTTP_204_NO_CONTENT