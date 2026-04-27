from typing import Any
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import logging


logger = logging.getLogger()

# models


class APIResponse(BaseModel):
    ok: bool
    rv: Any


class BlogModel(BaseModel):
    idx: int
    title: str
    content: str = ""


class BlogCreateModel(BaseModel):
    title: str
    content: str = ""


app = FastAPI()


class BlogHandler:
    def get(self):
        with open("./blogs.json", "r") as f:
            blogs = json.load(f)
            return blogs

    def create(self, blog_obj):
        blogs = self.get()
        blog_obj = blog_obj.model_dump()
        blog_obj["idx"] = len(blogs) + 1
        blogs.append(blog_obj)

        self.save(blogs)

        return blogs

    def update(self, blog_obj):
        idx = blog_obj.idx
        title = blog_obj.title
        content = blog_obj.content

        blogs = self.get()
        blog_item = blogs[idx - 1]
        blog_item["title"] = title
        blog_item["content"] = content
        blogs[idx - 1] = blog_item
        self.save(blogs)
        return blog_item

    def delete(self, idx):
        blogs = self.get()
        if idx > len(blogs) - 1:
            raise ValueError("Blog Object Does not Exist")
        blogs.pop(idx - 1)
        self.save(blogs)
        return blogs

    def save(self, blogs):
        with open("./blogs.json", "w") as f:
            json.dump(blogs, f)


blog_handler = BlogHandler()


@app.get("/blog")
def blogs():
    try:
        blogs = blog_handler.get()
        response_obj = APIResponse(ok=True, rv=blogs)
        return response_obj

    except Exception as e:
        logger.error(str(e))
        response_obj = APIResponse(ok=False, rv=[])
        raise HTTPException(status_code=404, detail=response_obj.model_dump())


@app.post("/blog")
def create_blog(payload: BlogCreateModel):
    try:
        rv = blog_handler.create(payload)
        response_obj = APIResponse(ok=True, rv=rv)
        return response_obj

    except Exception as e:
        logger.error(str(e))
        response_obj = APIResponse(ok=False, rv=[])
        raise HTTPException(status_code=404, detail=response_obj.model_dump())


@app.put("/blog/{id}")
def update_blog(payload: BlogModel):
    try:
        rv = blog_handler.update(payload)
        response_obj = APIResponse(ok=True, rv=rv)
        return response_obj

    except Exception as e:
        logger.error(str(e))
        response_obj = APIResponse(ok=False, rv=[])
        raise HTTPException(status_code=404, detail=response_obj.model_dump())


@app.delete("/blog/{id}")
def delete_blog(blog_idx: int):
    try:
        rv = blog_handler.delete(blog_idx)
        response_obj = APIResponse(ok=True, rv=rv)
        return response_obj

    except Exception as e:
        logger.error(str(e))
        response_obj = APIResponse(ok=False, rv=[])
        raise HTTPException(status_code=404, detail=response_obj.model_dump())
