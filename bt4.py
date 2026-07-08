# Phần 1. Phân tích & Đề xuất đa giải pháp
# 1. Phân tích Input / Output

# Input

# API:

# DELETE /students/{student_id}

# Ví dụ:

# DELETE /students/1

# Trong đó:

# student_id: ID của học viên cần xóa (lấy từ URL).

# Output thành công

# Status Code: 200 OK

# {
#     "message": "Xóa học viên thành công",
#     "data": {
#         "id": 1,
#         "full_name": "Nguyen Van A",
#         "email": "vana@gmail.com"
#     }
# }

# Output thất bại

# Status Code: 404 Not Found

# {
#     "detail": "Học viên không tồn tại trong hệ thống"
# }
# 2. Đề xuất các giải pháp
# Giải pháp 1: Tìm học viên trước rồi mới xóa (Khuyến nghị)

# Các bước:

# Tìm học viên theo student_id.
# Nếu không tồn tại → trả lỗi 404.
# Nếu tồn tại:
# Lưu thông tin học viên.
# db.delete(student).
# db.commit().
# Trả về thông tin học viên vừa xóa.

# Ưu điểm

# Dễ hiểu.
# Kiểm soát lỗi tốt.
# Trả được thông tin học viên sau khi xóa.
# Phù hợp với SQLAlchemy ORM.

# Nhược điểm

# Thực hiện thêm một câu lệnh SELECT trước khi DELETE.
# Giải pháp 2: Xóa trực tiếp bằng Query

# Ví dụ:

# db.query(StudentModel).filter(
#     StudentModel.id == student_id
# ).delete()
# db.commit()

# Sau đó kiểm tra số dòng bị ảnh hưởng.

# Ưu điểm

# Code ngắn hơn.
# Thực hiện nhanh.

# Nhược điểm

# Không lấy được thông tin học viên trước khi xóa.
# Khó trả dữ liệu về.
# Không thao tác trực tiếp trên object ORM.
# Phần 2. So sánh & Lựa chọn
# Tiêu chí	Giải pháp 1	Giải pháp 2
# Độ dễ hiểu	
# Số lượng code	Nhiều hơn	Ít hơn
# Kiểm soát lỗi	Rất tốt	Trung bình
# Kiểm tra học viên tồn tại	Có	Gián tiếp
# Phù hợp SQLAlchemy ORM	Rất phù hợp	Ít phù hợp hơn
# Tách logic vào Service	Dễ	Khó hơn
# Trả thông tin học viên đã xóa	Có	Không
# Lựa chọn

# Chọn Giải pháp 1.

# Lý do

# Đúng phong cách SQLAlchemy ORM.
# Kiểm tra được học viên có tồn tại hay không.
# Có thể trả về thông tin học viên sau khi xóa.
# Dễ bảo trì và mở rộng.
# Phù hợp với kiến trúc Service của FastAPI.
# Phần 3. Triển khai
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/student_db"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

class StudentModel(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)


app = FastAPI()


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Service
def delete_student_service(db: Session, student_id: int):
    student = db.query(StudentModel).filter(
        StudentModel.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Học viên không tồn tại trong hệ thống"
        )

    student_data = {
        "id": student.id,
        "full_name": student.full_name,
        "email": student.email
    }

    db.delete(student)
    db.commit()

    return student_data


# API
@app.delete("/students/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = delete_student_service(db, student_id)

    return {
        "message": "Xóa học viên thành công",
        "data": student
    }