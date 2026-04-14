from datetime import datetime

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.news import News


def seed() -> None:
    db = SessionLocal()
    try:
        if not db.scalar(select(News).where(News.url == "https://example.com/hok-news")):
            db.add(
                News(
                    game="hok",
                    title="KPL Demo News",
                    summary="这是王者荣耀示例资讯，用于本地演示。",
                    source="demo_source",
                    url="https://example.com/hok-news",
                    published_at=datetime.utcnow(),
                )
            )

        if not db.scalar(select(News).where(News.url == "https://example.com/valorant-news")):
            db.add(
                News(
                    game="valorant",
                    title="VCT Demo News",
                    summary="这是无畏契约示例资讯，用于本地演示。",
                    source="demo_source",
                    url="https://example.com/valorant-news",
                    published_at=datetime.utcnow(),
                )
            )

        db.commit()
        print("seed completed")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
