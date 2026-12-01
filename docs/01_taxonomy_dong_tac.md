# Phân nhóm động tác bóng rổ – Đúng / Sai (trích từ "BG BÓNG RỔ BAS 1107", Chương 2)

Nguồn: Chương 2 "Kỹ thuật bóng rổ" (tr. phần I Tấn công, II Phòng thủ). Mỗi động tác có mục
"Phân tích kỹ thuật" (= tiêu chí ĐÚNG) và "Những sai lầm thường mắc" (= nhãn SAI).

**Ký hiệu khả năng nhận diện từ video (cột Tier):**
- **P** = chỉ cần khung xương (pose) – góc khớp, vị trí tay/chân, thân người.
- **B** = cần thêm phát hiện bóng (vị trí/quỹ đạo bóng, điểm chạm).
- **R** = cần luật/ngữ cảnh theo thời gian (vd. chạy bước phải biết khi nào bóng rời tay, chân trụ có nhấc không).
- **X** = nguyên nhân huấn luyện, không quan sát được trực tiếp ("chưa nắm nguyên lý") → bỏ khỏi nhãn, thay bằng proxy đo được.

Lưu ý quan trọng: nhiều "sai lầm" trong giáo trình viết dạng mơ hồ ("phối hợp không nhịp nhàng", "không thả lỏng").
Muốn máy phân loại phải **vận hành hoá** thành đại lượng đo được (xem cột "Proxy đo được").

---

## NHÓM A – DI CHUYỂN KHÔNG BÓNG (tấn công)

| Động tác | Tiêu chí ĐÚNG (từ tài liệu) | Lỗi SAI (từ tài liệu) | Proxy đo được | Tier |
|---|---|---|---|---|
| A1 Chạy tự nhiên | Mắt quan sát sân; người hơi ngả trước; gối khuỵu tự nhiên; tay gập, thả lỏng | A1a Vai/tay gò bó, so vai; A1b Nhìn xuống đất / không quan sát | Độ nâng vai (vai–tai), biên độ đánh tay, góc cúi đầu (pitch đầu) | P |
| A2 Chạy biến tốc | 4-5 bước đầu ngắn nhanh; chậm lại: bước dài, ngả sau | A2a Đổi tốc không tự nhiên; A2b Độ ngả thân không hợp tốc độ | Độ dốc thân vs gia tốc; độ dài bước | P |
| A3 Chạy lùi | Gối gấp; thân hơi ngả trước; lưng hướng di chuyển | A3a Hay ngã/đứng cao; A3b Không theo dõi phía sau | Góc gối tối thiểu, chiều cao trọng tâm, xoay đầu | P |
| A4 Chạy nghiêng | Mũi chân hướng di chuyển; thân + mặt quay về bóng | A4 Cả thân và chân quay về hướng bóng | Góc lệch (hướng chân – hướng thân) | P |
| A5 Chạy biến hướng | Chân nghịch hướng đạp; thân xoay theo; chậm trước, nhanh sau | A5a Chuyển hướng không nhịp nhàng; A5b Không giấu ý định | Biến thiên vận tốc trước/sau đổi hướng | P |
| A6 Nhảy 2 chân | Khuỵu hạ trọng tâm; đạp gót→mũi; 2 tay vung dưới→trước→lên | Chạm đất cứng (không gập gối) | Góc gối lúc tiếp đất, biên độ vung tay | P |
| A7 Nhảy 1 chân (có đà) | Bước cuối dài, gót chạm đất; chân lăng mạnh; tay vung lên; tiếp đất gập chân | Tiếp đất thẳng chân | Góc gối lúc tiếp đất | P |
| A8 Dừng 2 bước | Bước 1 gót chạm, xoay ngoài, hạ trọng tâm; bước 2 miết bàn chân | A8a Chân di chuyển → chạy bước; A8b Mất thăng bằng | Trượt chân sau dừng (R); dao động trọng tâm | P/R |
| A9 Nhảy dừng | Nhảy 1 chân, thân hơi ngả sau; rơi 2 chân (cùng/lần lượt); khuỵu | Như A8a/A8b | Như A8 | P/R |
| A10 Quay người (trước/sau) | Gối trùng, trọng tâm thấp, chân rộng bằng vai; xoay trên nửa bàn chân trụ; chân kia chủ động bước | A10a Dời chân trụ → chạy bước; A10b Quay không hết, mất thăng bằng; A10c Không biết quay sau; thân nhấp nhô | Chân trụ dịch chuyển (R); biên độ nhấp nhô hông; góc xoay hông–vai | P/R |

## NHÓM B – KHỐNG CHẾ BÓNG: BẮT BÓNG

| Động tác | ĐÚNG | SAI | Proxy | Tier |
|---|---|---|---|---|
| B1 Bắt bóng 2 tay | TTCB chân rộng vai, gối khuỵu, thân hướng bóng; tay hình phễu/chữ A; ngón tay chạm trước rồi hoãn xung, kéo bóng về ngực | B1a Hình tay sai, không bắt được; B1b Bóng bật khỏi tay / lọt ra sau; (không chủ động đưa tay đón) | Tay duỗi ra đón trước khi chạm bóng; khoảng cách 2 cổ tay; tay kéo về ngực sau chạm; bóng còn trong tay sau bắt | P+B |
| B2 Bắt bóng 1 tay | Chủ động đưa tay đón, hoãn xung cổ tay, xoay người nhẹ, rồi giữ 2 tay | B2a Bóng rơi/bật; B2b Kéo bóng về bị rơi | Có hoãn xung (tay lùi theo bóng); giữ bóng sau 0.5s | P+B |

## NHÓM C – CHUYỀN BÓNG

| Động tác | ĐÚNG | SAI | Proxy | Tier |
|---|---|---|---|---|
| C1 2 tay trước ngực | Chân trước-sau, gối khuỵu; bóng trước bụng trên; ngả người, chân sau đạp; duỗi tay; cổ tay đẩy; kết thúc 2 lưng bàn tay hướng vào nhau | C1a Không dùng lực cổ tay/cầm bóng sai; C1b Tay-chân-thân không nhịp nhàng | Thứ tự duỗi: chân→thân→vai→khuỷu→cổ tay (độ trễ đỉnh vận tốc); tay duỗi hết lúc bóng rời | P+B |
| C2 2 tay bật đất | Như C1 nhưng xoay cổ tay hướng xuống; chạm nền ở 2/3 quãng từ người chuyền | C2a Dễ bị đoán ý (không giả); C2b Rơi bóng khi kéo về; điểm chạm sai | Điểm bóng chạm nền / khoảng cách | B |
| C3 2 tay trên đầu | Bóng cách trán ~5cm, khuỷu khép; ngả người trước + duỗi cẳng tay | C3a Bóng không đi xa; C3b Tay-chân không nhịp | Vị trí bóng so trán; ngả thân | P+B |
| C4 2 tay dưới thấp | Chân rộng hơn vai, gối khuỵu sâu; bóng ngang thắt lưng; 1 bước lên; vung 2 tay | (tài liệu không nêu mục sai riêng) | Góc gối, bước lên | P |
| C5 1 tay trên vai | Bóng ngực→vai, ngả sau rồi xoay người; khuỷu đưa sau→trước; ngón trỏ-giữa ra cuối | C5a Tay chân không nhịp, không xa; C5b Thân "vặn vỏ đỗ" | Xoay vai–hông; thứ tự dùng lực | P+B |
| C6 1 tay dưới thấp | Bóng ngực→sau dọc thân→lăng trước; thân xoay | C6a Không dùng cổ tay/không chắc; C6b Thân vặn vỏ đỗ, thiếu linh hoạt | Chân đối diện tay cầm bóng đưa trước | P+B |
| C7 1 tay bên mình | Bóng sang tay chuyền, vung ngang ra sau xoay thân; mặt phẳng ngang; vẩy cổ tay; có động tác giả | C7a Không nhịp; C7b Thứ tự lực sai; C7c Chuyền không chính xác; C7d Dễ lộ ý | Quỹ đạo tay phẳng ngang; thứ tự lực | P+B |
| C8 1 tay bật đất | TTCB như C7; vẩy cổ tay bật đất; giả bước trái, chuyền phải | C8a Không nhịp; C8b Thứ tự lực; C8c Dễ lộ ý (điểm chạm nền sai) | Điểm chạm 2/3 quãng | P+B |
| C9 Chuyền kín (dưới tay / sau lưng / qua vai) | Vẩy tay biên độ ngắn, kết thúc mạnh; giấu hướng chuyền | – | Biên độ tay ngắn | P+B |

## NHÓM D – DẪN BÓNG

| Động tác | ĐÚNG | SAI | Proxy | Tier |
|---|---|---|---|---|
| D1 Dẫn tại chỗ / di chuyển (cao–thấp tay) | Gối khuỵu, trọng tâm thấp; mắt quan sát sân; bàn tay xoè, cổ tay thả lỏng; bóng nảy tới ngang thắt lưng; di chuyển: bóng ở phía trước-bên cạnh chân cùng tay; che bóng bằng thân + tay kia | D1a Cổ tay cứng, tiếp xúc bóng sai chỗ; D1b Hay mất bóng; D1c Nhìn bóng (cúi đầu); D1d Bóng ở trước mặt / giữa người; D1e Không dùng tay kia bảo vệ | Pitch đầu (nhìn xuống); độ cao nảy; vị trí bóng so thân; tay tự do | P+B |
| D2 Đổi hướng / đổi tay (sau lưng, giữa 2 chân, trước người) | Tay đặt mặt bên bóng, duỗi theo hướng; chuyển bóng qua sau lưng/qua giữa 2 chân | (tài liệu không nêu riêng) | Quỹ đạo bóng; cách chân đối phương | P+B |
| D3 Dẫn thay đổi tốc độ | Độ nảy cao + góc nghiêng nhỏ → nhanh; nảy thấp-gần → chậm | – | Độ cao nảy vs vận tốc | B |

## NHÓM E – NÉM RỔ

| Động tác | ĐÚNG | SAI | Proxy | Tier |
|---|---|---|---|---|
| E1 Tại chỗ 2 tay trước ngực | Chân rộng vai; khuỷu ép sườn; đạp chân vươn thân; xoay cổ tay; ngón cái-trỏ-giữa đẩy; kết thúc trọng tâm chân trước | E1a Đường bóng thấp; E1b Không nhịp nhàng; E1c Không tới rổ ở cự ly xa | Góc ra bóng (quỹ đạo); độ duỗi khuỷu | P+B |
| E2 Tại chỗ 1 tay trên cao | Chân cùng bên tay ném đứng trước; bóng lên bên trán cách ~5cm; khuỷu hướng rổ; tay kia đỡ; chân→thân→tay; gập cổ tay, ra tay trỏ-giữa; xoáy ngược | E2a Cầm bóng/đặt bóng/TTCB sai (chân sai bên); E2b Đường bóng thấp, khuỷu không nâng (duỗi cẳng tay sớm, góc ra tay nhỏ); E2c Không gập cổ tay, miết ngón; E2d Không phối hợp lực toàn thân | Chân nào ở trước; góc khuỷu tại set point; độ cao khuỷu so vai; duỗi khuỷu sớm/muộn; follow-through (cổ tay gập); góc ra bóng | P+B |
| E3 Nhảy ném 1 tay | Đạp 2 chân nhảy thẳng; bóng thắt lưng→trên đầu; ném ở điểm cao nhất; tay trái rời bóng khi duỗi phải; nhảy thẳng, không lao về trước | E3a Bóng ra muộn, cầm không chắc; E3b Không nhịp, lực yếu; E3c Lao người về trước; (ném trước/sau đỉnh nhảy) | Thời điểm bóng rời tay so đỉnh nhảy (hip); độ trôi ngang khi tiếp đất | P+B+R |
| E4 Di động 2 bước ném 1 tay trên cao (lên rổ) | Dẫn cuối mạnh; bắt bóng khi bay; bước 1 dài-thấp, bước 2 ngắn; nhảy bằng chân đối bên; nâng đùi; bóng thắt lưng→vai; ném ở điểm cao nhất; 2 chân rơi cùng lúc | E4a Bước sai → chạy bước; E4b Vội vàng, lao người, không dừng trên không, bóng muộn; E4c Bắt bóng không chắc (tay kia không đỡ); E4d Không phối hợp toàn thân | Đếm bước sau khi giữ bóng (R); độ dài bước1/bước2; chân giậm; ném ở đỉnh | P+B+R |
| E5 2 bước 1 tay dưới thấp | Bước như E4; tay ngửa, vòng cung lên chếch trước mặt; trỏ-giữa; lòng bàn tay hướng rổ | E5a Bước sai; E5b Cầm bóng không chắc; E5c Tay cứng, không thẳng; E5d Không vẩy cổ tay | Như E4 + duỗi khuỷu | P+B+R |
| E6 2 bước 2 tay dưới thấp | Hai tay ngửa đỡ dưới bóng; ra bóng 6 ngón | E6a Bước sai; E6b Vội; E6c 2 tay ra bóng không thẳng | Như E4 | P+B+R |
| E7 2 bước móc xuôi | Tay áp mang tai; xoay cổ tay chiều kim đồng hồ, chạm bảng; trỏ-giữa | E7a Vội; E7b Không xoay cổ tay; E7c Không nhịp; E7d Bị cản | Như E4 | P+B+R |
| E8 2 bước móc ngược | Mở góc ném; xoay cổ tay ngược chiều kim đồng hồ; áp út-út | E8a Vội; E8b Không xoay cổ tay; E8c Không nhịp | Như E4 | P+B+R |
| E9 Ném móc câu | Chân khác bên tay ném bước lên; thân vai quay rổ; chân cùng bên co; tay áp tai; lòng bàn tay hướng rổ | E9a Tay-chân không nhịp; E9b Dễ bị cản (tay gần người phòng thủ) | Tay ném xa người phòng thủ; chân co | P+B |

## NHÓM F – ĐỘT PHÁ CÁ NHÂN

| Động tác | ĐÚNG | SAI | Proxy | Tier |
|---|---|---|---|---|
| F0 TTCB đột phá | Chân rộng vai+, gối gấp, thân thấp, mặt hướng rổ; chân thuận trước | – | Góc gối | P |
| F1 Bước chéo | Chân sau bước chéo qua mũi chân trước; bóng ngực→thắt lưng→ra trước; bóng rời tay TRƯỚC khi chân trụ rời đất; bóng chạm đất ngang mũi chân | F1a Bị đoán ý (không giả); F1b Chạy bước (chân trụ nhấc trước khi bóng rời) | Thời điểm chân trụ rời đất vs bóng rời tay | P+B+R |
| F2 Bước thuận | Bước chếch ngang, thân xoay, tỳ vai; bóng rời tay trước khi chân trụ rời | F2a, F2b như F1 | như F1 | P+B+R |

## NHÓM G – DI CHUYỂN PHÒNG THỦ

| Động tác | ĐÚNG | SAI | Proxy | Tier |
|---|---|---|---|---|
| G1 Tư thế chân trước-sau | Rộng vai, gối khuỵu, gót hơi kiễng, thân ngả trước; tay cùng bên chân trước giơ cao, tay kia dang ngang | Đứng cao, tay buông, đứng thẳng | Góc gối, độ cao hông, vị trí 2 tay | P |
| G2 Tư thế 2 chân song song | Rộng hơn vai, gối khuỵu, gót kiễng; trọng tâm giữa 2 chân (*tài liệu ghi nhầm tiêu đề là "chân trước chân sau"*) | như trên | như trên | P |
| G3 Trượt ngang | Khởi đầu 2 chân song song, hạ thấp; chân gần hướng đi bước, chân kia kéo theo; **không nhấp nhô**, không bắt chéo chân; tay bên hướng đi hạ thấp | G3a Chậm, mất thăng bằng; G3b Đổi hướng chậm; G3c Tay chân không nhịp | Dao động chiều cao hông (nhấp nhô); chân chéo nhau; chân nhấc cao; vị trí tay | P |
| G4 Trượt tiến | Má trong chân sau đạp, chân trước bước, chân sau kéo theo; tay chân trước giơ cao | như G3 | như G3 | P |
| G5 Trượt lùi | Nửa bàn chân trước đạp; chân sau bước lùi; chân trước theo | như G3 | như G3 | P |

## NHÓM H – CƯỚP / PHÁ / CẮT BÓNG

| Động tác | ĐÚNG | SAI | Proxy | Tier |
|---|---|---|---|---|
| H1 Cướp bóng – kéo về | Một tay trên một tay dưới; giật về + quay thân; bóng xoay trục ngang | Phạm lỗi va chạm | Tay trên-dưới bóng; quay thân | P+B |
| H2 Cướp bóng – đẩy ra | Bước bên cạnh, 2 tay đẩy bóng ra trước + lao người | Phạm lỗi | – | P+B |
| H3 Phá bóng khỏi 2 tay | Bước khuỵu, duỗi tay; phá từ dưới lên đúng lúc bắt bóng | Phá muộn; chạm người (phạm lỗi) | Thời điểm chạm bóng; chạm cơ thể | P+B |
| H4 Phá bóng khi dẫn | Từ bên cạnh: tay gần, đúng lúc bóng vừa nảy lên; từ sau: lúc mới đột phá | Phá sai thời điểm | Pha nảy của bóng | P+B |
| H5 Phá bóng khi ném rổ | Tay chạm bóng, bàn tay gập đặt phía trên bóng | Chạm tay người ném (lỗi) | Thời điểm | P+B |
| H6 Cắt bóng | Tăng tốc vượt lên trước theo hướng bóng; dùng vai+2 tay chắn; nghiêng người tránh chạm; dẫn bóng ngay sau khi cắt | Chạm người tấn công; chạy bước | – | P+B+R |

## NHÓM I – PHÒNG THỦ CÁ NHÂN

| Động tác | ĐÚNG | SAI | Proxy | Tier |
|---|---|---|---|---|
| I1 Tư thế phòng thủ cao/trung bình/thấp | Cao: chân trước-sau rộng vai, gối hơi khuỵu; Trung bình: rộng hơn vai, khuỵu; Thấp: khuỵu nhiều, 2 tay dang ngang chếch xuống | Mất thăng bằng, đứng cao | Góc gối, độ rộng chân, tay | P |
| I2 Phòng thủ khi đối phương ném | Chân trước-sau, tay cùng bên chân trước giơ cao chắn, tay kia dang ngang; khoảng cách 1-2 bước | Không phù hợp hướng tấn công; không giơ tay | Tay cao; khoảng cách | P |
| I3 Phòng thủ khi đối phương dẫn | 2 chân song song, 2 tay dang ngang chếch xuống; trượt ngang/tiến/lùi | như I2 | – | P |
| I4 Phòng thủ khi đột phá | Chân trước-sau, trọng tâm thấp, gối khuỵu nhiều; trượt về trước/ngang | Mất thăng bằng để qua người; thiếu chủ động | Độ thấp trọng tâm | P |
| I5 Kèm người không có bóng | Gần rổ hơn người tấn công; nhìn cả người và bóng; ba hướng đứng (mặt/chếch/lưng) | – | Vị trí tương đối 3 điểm (rổ–PT–TC) | P (đa người) |
| I6 Kèm người có bóng | Càng gần rổ càng chặt; thẳng hàng rổ–PT–TC | – | – | P (đa người) |

---

## Số liệu tổng hợp

- **9 nhóm**, ~**50 động tác**, ~**120 nhãn lỗi** gốc (một phần cần gộp/vận hành hoá).
- Lỗi quan sát chắc chắn từ khung xương (Tier P): nhóm A, G, I và một phần C/D/E (tư thế, góc khớp).
- Lỗi cần bóng/luật (Tier B/R): chạy bước, bóng rời tay muộn, điểm chạm nền, cướp bóng.
- Lỗi X (nguyên nhân giảng dạy) bị loại khỏi nhãn.

## Đề xuất giai đoạn đầu (MVP) – chọn 5-6 động tác phổ biến, đo được, dữ liệu dễ kiếm
1. **E2 Ném rổ 1 tay tại chỗ** (và nhảy ném E3) – nhiều video nhất, lỗi đo được qua khớp tay/khuỷu.
2. **D1 Dẫn bóng** – lỗi: nhìn bóng, bóng ở trước, đứng cao.
3. **C1 Chuyền 2 tay trước ngực** – lỗi: thứ tự duỗi, kết thúc.
4. **G3 Trượt ngang phòng thủ** – lỗi: nhấp nhô, chéo chân, đứng cao.
5. **I1 Tư thế phòng thủ**.
6. **E4 Lên rổ 2 bước** – lỗi chạy bước (khó nhất, cần luật R).
