# Hướng dẫn dịch Rust Book sang tiếng Việt

Nguồn: https://doc.rust-lang.org/stable/book/ — bản Markdown gốc tiếng Anh nằm ở `_en/<tên-file>.md`.
Bản dịch ghi vào `rust-book/<cùng-tên-file>.md`.

## Quy tắc bắt buộc

1. **Dịch ĐẦY ĐỦ từng câu, từng đoạn.** Không tóm tắt, không gộp đoạn, không bỏ câu, không thêm nhận xét riêng.
   Số đoạn văn, số heading, số bullet, số bảng của bản dịch phải bằng bản gốc.
2. **Code block giữ NGUYÊN 100%** (kể cả comment trong code, output terminal, thông báo lỗi compiler). Không dịch, không sửa, không cắt bớt.
3. Inline code (`` `...` ``), URL, tên file, tên crate, lệnh terminal: giữ nguyên.
4. Giữ nguyên cấu trúc Markdown: cấp heading (`##`, `###`), list, bảng, link, ảnh, dòng `<!-- source: ... -->` ở đầu file.
5. Link nội bộ dạng `ch04-01-what-is-ownership.md#...` giữ nguyên href; chỉ dịch phần chữ hiển thị.
6. Heading: dịch sang tiếng Việt, có thể kèm thuật ngữ gốc trong ngoặc khi là khái niệm, vd. `## Ownership là gì?`.
7. Caption listing: `[Listing 4-1](#listing-4-1): A variable and...` → `[Listing 4-1](#listing-4-1): Một biến và phạm vi...` (giữ chữ "Listing").
8. Văn phong: tự nhiên, rõ ràng, xưng "bạn" với người đọc, "chúng ta" khi tác giả nói. Không dịch word-by-word cứng nhắc.
9. Đoạn văn bản gốc bị xuống dòng giữa câu (hard-wrap ~80 cột) — bản dịch có thể viết mỗi đoạn trên một dòng hoặc wrap tuỳ ý, nhưng giữ dòng trống phân cách đoạn.

## Thuật ngữ — GIỮ tiếng Anh (có thể giải thích tiếng Việt ở lần xuất hiện đầu trong file)

ownership, borrow / borrowing, borrow checker, reference, lifetime, trait, trait object, generic(s),
closure, iterator, crate, package, module, macro, struct, enum, tuple, slice, vector, string slice,
smart pointer, `Box<T>`, `Rc<T>`, `RefCell<T>`, stack, heap, scope, pattern, match, panic,
async, await, future, stream, runtime, thread, channel, mutex, deadlock, race condition,
compile time, runtime, compiler, unsafe, raw pointer, workspace, release profile, toolchain,
method, associated function, implement / implementation (có thể dịch "triển khai"), type, field,
variant, binding, shadowing, mutable / immutable (hoặc "khả biến"/"bất biến" kèm gốc), test, unit test, integration test.

## Dịch sang tiếng Việt

variable → biến; function → hàm; value → giá trị; argument → đối số; parameter → tham số;
error → lỗi; memory → bộ nhớ; data → dữ liệu; keyword → từ khóa; expression → biểu thức;
statement → câu lệnh; loop → vòng lặp; condition → điều kiện; project → dự án; chapter → chương;
section → phần; library → thư viện; program → chương trình; collection → collection (hoặc "tập hợp").
