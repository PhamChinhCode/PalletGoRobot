# Bộ cắt laser, hàn và in cho cụm trụ quay, trục nâng và khay mạch

Thay cho các chi tiết trước đây phải phay CNC hoặc chấn. Số đo hàng mua trong mô hình lấy từ bảng thông số hoặc ảnh nơi bán: **đo hàng thật trước khi đặt cắt**. Chưa có gì được làm thật.

`SL` trong tên file là số lượng cho **cả robot**.

## 1. Đo trước

| Chỗ đo | Thiết kế đang dùng | Dùng ở |
|---|---|---|
| Ổ xoay RU42, vành ngoài | 6 lỗ trơn 3,4 mm trên vòng 57 mm | vành ép, puly vành, tấm mũi tay |
| Ổ xoay RU42, vành trong | 6 lỗ ren M3 trên vòng 28 mm | các lá moay ơ |
| Vòng bi F688ZZ | 8 x 16 x 5, vành 18 x 1,1 | đế trụ, gối trên vít me |
| Ống đồng 8 x 5 | lọt trục thép 5 mm và trục động cơ 5 mm, chạy trong ổ MR128 | trục băng tải |
| Động cơ NEMA17 | thân tối đa 42,3 mm, trục dài 22 mm, lỗ M3 sâu 3,5 mm | má khoang ngoài, khay mạch, đế trụ |
| Bề dày inox thật | 2,0 mm | bốn lá moay ơ cộng vòng kê in phải cao 21 mm; tấm mỏng hay dày hơn thì in vòng kê và cắt ống đệm cao bù |
| Lỗ sau khi cắt laser | đúng số trong file | cắt thử một miếng để biết bù vết cắt |

## 2. Cắt laser

- `inox304_2mm`: inox 304. Má hông đỡ tay là tấm phẳng, cắt xong dùng luôn, không hàn; tấm mỏng nên hai dầm ray phải dài 336 mm.
- `dem_xe_truoc`, `dem_xe_sau` (trong `inox304_2mm`): mỗi loại hai lá chồng nhau thành 4 mm, không hàn. Hai lỗ 2,5 mm ở đệm sau là lỗ mồi ren M3: kẹp chặt hai lá với nhau, khoan lại cho sạch mép rồi taro một lần suốt 4 mm, đánh dấu chiều để lắp lại đúng như vậy.
- Tấm mũi tay và tấm xe ngang không hàn. Tấm phải phẳng trong 0,1 mm; khoét côn lỗ M3 bằng tay sau khi cắt: tấm xe ngang 22 lỗ ở mặt trên, tấm mũi tay 2 lỗ ở mặt dưới.
- `mica`: hai tấm hông (3 mm, cùng một hình, tấm trái lật mặt; tám lỗ khóa móc vào chốt) và hai khay mạch (5 mm). Dùng **mica đúc** (cast acrylic), không dùng loại đùn vì dễ nứt quanh lỗ. Không khoét côn, không bôi keo khóa ren, không lau bằng cồn hay axeton. Đo bề dày tấm thật trước khi cắt khe của cánh khay (khe 5,2 mm).
- `nhom_5mm`: má khoang ngoài (4 tấm cùng hình, hai tấm lật mặt) và má khoang giữa (2 tấm). Lỗ nhỏ ở lớp `KHOAN_TAY` thì khoan tay. Ba lỗ 3,6 mm ở má ngoài khoét hốc đáy phẳng 7 mm sâu 1 mm, hai lỗ 4,5 mm khoét côn, đều ở mặt quay vào làn hàng.
- Không cần chấn. Lỗ khoét côn cho vít chìm làm tay sau khi hàn: tấm xe nâng (10 lỗ M3, 7 lỗ M4), vành ép (6 lỗ M3 lệch 30 độ). Mặt khoét xem trong mô hình 3D.
- Pad bên trái và bên phải cùng một hình, chỉ lật lại.

## 3. Hàn (`han_xong_step` là hình sau khi hàn)

Hàn TIG, đính trước, hàn từng đoạn ngắn so le cho đỡ vênh. Lấy một đoạn nhôm 2020 thừa làm dưỡng cho các chi tiết ôm nhôm.

| Chi tiết | Số bộ | Pad cho mỗi bộ | Phải phẳng, không có mối hàn |
|---|---|---|---|
| Đế trụ | 1 | tấm, 2 vòng ổ bi, vách sau, trái, phải, 2 gân | lòng hộp, mặt dưới quanh trục quay (vòng 43 mm) |
| Ke đỡ con trượt tay | 2 (đối xứng) | đế, vách, 4 gân, 1 gân thấp | mặt bắt con trượt, trong 0,1 mm |
| Ke đai ốc nâng | 1 | 2 lá đế chồng nhau, vách, 2 gân | mặt đai ốc ngồi |
| Tấm xe nâng | 1 | tấm, 2 gân | mặt sau, trong 0,2 mm |
| Gối trên vít me | 1 | nắp, 2 tai, vòng ổ bi | lòng chữ U |
| Gá động cơ ngang | 1 | 2 pad, 2 gân | hai mặt bắt vít |
| Ke bắt má khoang | 12 (6 trái, 6 phải) | 2 cánh | hai mặt ngoài |
| Cữ trôi | 1 | 4 lá chữ C, chỉ hàn đính ở miệng | hai mặt cong |
| Lá càng | 2 | thép dẹt 15 x 5 mua sẵn: đoạn 120 và 65,5 mm | xem `la_cang.step` |

Moay ơ **không hàn**: xếp lá theo số trong tên file từ dưới lên: 1 lá trơn, lá vấu, lá lục giác, 1 lá trơn. Trên cùng là vòng kê in 3D (`vong_ke_moay_o`) với bốn ống đệm kim loại M4, ngoài 7 mm, dài 13 mm; ống không được cao hơn vòng. Mép khuyết của vòng quay ra trước để né đầu vít M5 dưới chân trụ.

## 4. In (`in_petg_cf`)

File đã đặt sẵn mặt xuống bàn in. **In thử 2 `chot_moc`, 1 `lay_khoa_tam_hong` và cắt thử một miếng mica có hai lỗ khóa cách nhau 60 mm trước khi làm cả bộ**: mũ phải lọt lỗ tròn, tấm trượt xuống bằng tay được, lẫy tự bật và ấn lún được. `lay_khoa_tam_hong` in nằm nghiêng như trong file, đừng xoay lại. In 6 thành, đặc. Đo ba nút thật trước khi in `bang_nut`: lỗ đang vẽ 22,4, 19,2 và 20,2 mm. Cánh khay cần 5 thành. Pad đầu má (loại A và B đối xứng nhau), gờ chặn cửa khoang, ke chặn cuối làn phải in đặc 100 %, không xoay lại hướng. Đáy hốc puly vành và gân giá vòm có thể cần giá đỡ. Ép ren đồng M3, M4 sau khi in.

## 5. Độ bền

Kết quả tính nằm trong tab thử của từng chi tiết ở mô hình 3D. Đó là ước lượng cho từng chi tiết riêng, **chưa tính mối hàn, vít và mỏi**. Nhờ người có chuyên môn xem lại, rồi thử tải tĩnh trước khi cho robot chạy.
