# fairbalance-lab — cân bằng công bằng theo luật nhân đôi: hai cản trở là đủ, kiểm chứng chính xác

Mô phỏng chính xác quy mô nhỏ bài toán của **Fair balancing of numbers
under the doubling rule** (Tom Freudenberg, Torben Schürenberg,
[arXiv:2612.34504](https://arxiv.org/abs/2612.34504), nộp 21/12/2026).
Chỉ đọc abstract nên đây là **tái dựng tường minh**, không phải tái
lập bài báo. Abstract công bố: N token trên k ô, mỗi ô ban đầu ít
nhất 1 token; một nước đi lấy từ một ô đúng số token một ô khác đang
có và đặt lên ô đó, tức ô nhận **tăng gấp đôi**; đích là phân phối
công bằng (hai ô bất kỳ lệch nhau tối đa 1). Với 12 token trên 3 ô
một số phân phối đầu không cân bằng được, còn 16 token trên 4 ô thì
mọi phân phối đều được. Hai sự kiện gánh toàn bộ phân tích: **phần lẻ
của gcd các số token không bao giờ đổi**, và **số ô có số token lẻ
không bao giờ tăng**; với k≥3 đó là hai cản trở duy nhất. Hệ quả:
mọi phân phối đầu cân bằng được khi và chỉ khi mọi thừa số nguyên tố
lẻ p của N thỏa p·k>N, đồng thời N<2k hoặc N lệch tối đa 1 khỏi một
bội của 2k (khẳng định tác giả công bố, chưa tái lập chứng minh).

## Mô hình tái dựng

- Trạng thái là bộ có thứ tự (a₁,…,aₖ), tổng N. Nước đi: chọn ô cho
  i và ô nhận j≠i với a_i ≥ a_j > 0, đặt a_i −= a_j, a_j ×= 2. Ô
  bằng 0 (sinh ra khi ô cho bằng ô nhận) **chết vĩnh viễn**: nhân đôi
  0 vẫn là 0 — BFS ở đây giữ cả các trạng thái có ô 0.
- Đích công bằng: q=⌊N/k⌋, r=N mod k; r ô giữ q+1, k−r ô giữ q.
  gcd của đích là q nếu r=0, ngược lại 1; số ô lẻ của đích là r nếu
  q chẵn, k−r nếu q lẻ.
- **Dự đoán hai cản trở**: trạng thái khả thi khi phần lẻ của
  gcd(trạng thái) bằng phần lẻ của gcd(đích) **và** số ô lẻ của
  trạng thái ≥ số ô lẻ của đích.
- Oracle chính xác: BFS ngược từ mọi trạng thái công bằng trên đồ
  thị có hướng đầy đủ (kể cả ô 0) cho khoảng cách tối ưu tới đích.
- Đối chứng: công thức phổ quát của abstract, greedy giảm khoảng
  cách L1 tới đa tập công bằng, descent ngẫu nhiên hoá, và sinh
  trạng thái khả thi lớn bằng nước đi ngược từ đích. Mọi kết luận
  đều là số nguyên chính xác, thư viện chuẩn thuần.

## Phát hiện chính (benchmark 8 bảng, ~107 giây)

- **Đặc trưng hai cản trở đúng tuyệt đối ở mọi census k≥3 đã thử**:
  k=3 N≤36 (7.140 trạng thái), k=4 N≤28 (20.475), k=5 N≤22
  (26.334), k=6 N≤18 (18.564), k=8 N≤16 (12.870) — **0 sai lệch**
  giữa dự đoán hai cản trở và BFS chính xác. Hai ví dụ abstract tái
  hiện: (12,3) chỉ 52/55 trạng thái khả thi — ba trạng thái chết là
  các hoán vị của (3,3,6) với phần lẻ gcd bằng 3≠1; (16,4) khả thi
  455/455.
- **k=2 gãy đúng tại N=17**: tới N=16 hai cản trở vẫn đủ, nhưng
  N=17 có 8/16 trạng thái thỏa cả hai cản trở mà không tới được đích
  (ví dụ (3,14)); N=31 sai lệch 20/30. Điều kiện k≥3 của abstract là
  sắc, không phải kỹ thuật chứng minh.
- **Công thức phổ quát khớp census mọi (N,k) đã thử** (k=3..6).
  Riêng k=3, danh sách N phổ quát tới 80 là 3,4,5,6,7 rồi đúng các
  **số nguyên tố** 11,13,17,…,79: hợp số có thừa số lẻ p≤N/3 bị
  loại bởi điều kiện đầu, lũy thừa của 2 từ 8 trở đi có N mod 6 ∈
  {2,4} bị loại bởi điều kiện sau. k=4 thưa hơn hẳn: 4–9, 16, 17,
  23, 31, 32, 41, 47, 64, 71, 73, 79.
- **Khả thi có thể khan hiếm cực đoan**: khi r=0 và q lẻ, đích đòi
  mọi ô lẻ và phần lẻ gcd bằng q — (15,5) và (20,4) chỉ có đúng
  **1 trạng thái khả thi là chính đích**; (28,4) khả thi 0,03%,
  (18,6) 0,02%, (60,4) 1/32.509. Ngược lại khi N nguyên tố (k=3,
  N=23) hoặc (20,5), (24,6): khả thi 100%/100%/99,94%.
- **Cản trở nào cắn tùy chế độ**: r>0 thì gcd đích bằng 1 và cản trở
  ô-lẻ thường là cái cắn ((14,5): 365 trạng thái chết vì ô lẻ, 0 vì
  gcd; (16,5): 735 so 0); r=0, q chẵn thì ô lẻ không bao giờ cắn
  (đích 0 ô lẻ) và gcd cắn toàn bộ ((24,4): 1.736 chết vì gcd, chỉ
  35 khả thi); r=0, q lẻ cả hai cùng cắn ((15,5): 875 chết cả hai,
  125 chỉ gcd). Không có chế độ nào một cản trở là thừa.
- **Khoảng cách tới đích ngắn và tăng chậm**: k=3 N=23→160 khoảng
  cách tối đa 6→16, trung bình 3,26→10,35; trạng thái khó nhất
  thường dồn gần hết token vào một ô ((1,1,21), (1,1,1,1,16),
  (3,3,154)). k=5 N=20 tối đa 8, trung bình 3,98. Đường ngắn nhất
  khôi phục được và kiểm chứng từng nước đi trong test.
- **Động lực cạnh**: số ô lẻ chỉ giảm **0 hoặc đúng 2** mỗi nước đi
  (ô nhận lẻ + ô cho lẻ → cả hai chẵn; mọi trường hợp khác giữ
  nguyên số ô lẻ — tính chẵn lẻ của số ô lẻ bị khóa bởi N). Tỉ lệ
  cạnh giảm-2 khoảng 30–33%. Bất biến phần lẻ gcd + số ô lẻ không
  tăng đúng trên **mọi cạnh** đã liệt kê (0 vi phạm).
- **Bẫy ở khắp nơi**: nhiều cấu hình mà **mọi** trạng thái khả thi
  chưa công bằng đều có một nước đi phá khả thi — (20,3): 129/129,
  (14,4): 260/260, (19,4): 476/476, (21,4): 640/640 — trong khi
  nước đi tạo ô 0 chỉ là một phần nhỏ của các nước phá ((20,3):
  9/129 trạng thái có nước tạo 0). Cơ chế phá chính là giảm số ô lẻ
  xuống dưới mức đích, không phải ô 0. Ngoại lệ: (16,4) chỉ 238/454
  và (18,5) 2.175/2.295 trạng thái có nước phá.
- **Greedy L1 chỉ đúng khoảng một nửa ở k nhỏ**: thành công
  49,4% (23,3), 49,1% (23,4), 41,5% (31,4) trạng thái khả thi —
  nhưng khi thành công thì gần tối ưu (bước trung bình 3,05 so tối
  ưu 3,26 ở (23,3), tỉ lệ tối đa 1,00; (23,4) 4,77 so 4,36, tối đa
  1,50×). k=5 dễ hơn hẳn: 92,4% ở (20,5). Greedy không bao giờ thắng
  BFS và không bao giờ "thành công" trên trạng thái bất khả thi.
- **N lớn: trạng thái ngẫu nhiên hầu như không bao giờ khả thi khi
  q có thừa số lẻ** — 0/30 mẫu dự đoán khả thi ở cả (1000,10),
  (10000,20), (30000,5) vì phần lẻ gcd của đích lần lượt là 25,
  125, 375 trong khi gcd ngẫu nhiên thường bằng 1. Trên trạng thái
  khả thi sinh bằng nước đi ngược, greedy đạt 20/20 ở (1000,10)
  (trung bình 12,7 bước) và 4/5 ở (10000,20), nhưng chỉ 3/10 ở
  (30000,5); descent ngẫu nhiên hoá 19/20, 4/5, 4/10 — k nhỏ và N
  lớn vẫn cần thuật toán xây dựng thật của bài báo, heuristic mù
  không đủ.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 22 test, ~5 giây
python3 -u -m benchmarks.bench             # 8 bảng, ~107 giây
```

## Giới hạn

Chỉ đọc abstract: thuật toán xây dựng tường minh của bài báo chưa
được đối chiếu; ở đây BFS chính xác đóng vai oracle và greedy/descent
là heuristic tự chế. Census giới hạn ở N,k nhỏ vì số trạng thái là
C(N−1,k−1) (cộng trạng thái ô 0); khẳng định "hai cản trở là đủ" ở
đây là kiểm chứng census, không phải chứng minh. Nước đi tạo ô 0
được phép trong mô hình (abstract không cấm tường minh); nếu luật
gốc cấm ô rỗng thì khoảng cách có thể dài hơn nhưng tính khả thi
không đổi, vì ô 0 không bao giờ hồi phục được và đích không chứa 0.

## English summary

Exact small-scale reconstruction of fair balancing under the doubling
rule (arXiv:2612.34504, abstract only). Reverse BFS over the full
directed state graph (zero fields included) confirms the abstract's
two-obstruction characterisation with zero mismatches for k>=3 across
~85k census states, reproduces the (12,3) vs (16,4) examples, and
shows k=2 first breaks at N=17. The universal-(N,k) formula matches
every census; for k=3 the universal N are 3..7 and the primes.
Feasibility can be vanishingly scarce (only the fair state itself at
(15,5) and (20,4)); odd-field count drops only by 0 or 2 per move;
in many configurations every feasible non-fair state has a move that
destroys feasibility, mostly by dropping the odd count below target
rather than by creating a zero. L1-greedy succeeds on only ~half of
feasible states at k=3,4 but is near-optimal when it succeeds;
random large states are essentially never feasible when the fair
quotient has an odd factor. 22 unit tests, standard library only.
