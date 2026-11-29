<!-- source: https://doc.rust-lang.org/stable/book/appendix-07-nightly-rust.html -->

## Phụ lục G - Rust được tạo ra như thế nào và “Nightly Rust”

Phụ lục này nói về cách Rust được tạo ra và điều đó ảnh hưởng đến bạn ra sao với tư cách là một lập trình viên Rust.

### Ổn định mà không trì trệ

Là một ngôn ngữ, Rust quan tâm *rất nhiều* đến sự ổn định của code bạn viết. Chúng tôi muốn Rust là một nền tảng vững chắc như đá để bạn xây dựng trên đó, và nếu mọi thứ liên tục thay đổi thì điều đó là không thể. Đồng thời, nếu không thể thử nghiệm các tính năng mới, chúng tôi có thể không phát hiện ra những sai sót quan trọng cho đến sau khi phát hành, lúc mà chúng tôi không thể thay đổi gì được nữa.

Giải pháp của chúng tôi cho vấn đề này là cái mà chúng tôi gọi là “ổn định mà không trì trệ” (stability without stagnation), và nguyên tắc chỉ đạo của chúng tôi là: bạn không bao giờ phải e ngại việc nâng cấp lên một phiên bản Rust stable mới. Mỗi lần nâng cấp đều nên diễn ra nhẹ nhàng, nhưng cũng nên mang lại cho bạn tính năng mới, ít bug hơn và thời gian compile nhanh hơn.

### Tu, tu! Các kênh phát hành và việc lên tàu

Việc phát triển Rust vận hành theo một *lịch tàu chạy* (train schedule). Tức là, toàn bộ quá trình phát triển được thực hiện trên nhánh main của repository Rust. Các bản phát hành tuân theo mô hình tàu phát hành phần mềm (software release train), mô hình đã được Cisco IOS và các dự án phần mềm khác sử dụng. Rust có ba *kênh phát hành* (release channel):

- Nightly
- Beta
- Stable

Hầu hết các lập trình viên Rust chủ yếu dùng kênh stable, nhưng những ai muốn thử các tính năng mới mang tính thử nghiệm có thể dùng nightly hoặc beta.

Đây là một ví dụ về cách quy trình phát triển và phát hành hoạt động: giả sử nhóm Rust đang làm việc cho bản phát hành Rust 1.5. Bản phát hành đó đã diễn ra vào tháng 12 năm 2015, nhưng nó sẽ cho chúng ta những số phiên bản thực tế. Một tính năng mới được thêm vào Rust: một commit mới được đưa vào nhánh main. Mỗi đêm, một phiên bản nightly mới của Rust được tạo ra. Mỗi ngày đều là một ngày phát hành, và các bản phát hành này được hạ tầng phát hành của chúng tôi tạo ra tự động. Vì vậy, theo thời gian, các bản phát hành của chúng tôi trông như thế này, mỗi đêm một lần:

```text
nightly: * - - * - - *
```

Cứ mỗi sáu tuần, đến lúc chuẩn bị một bản phát hành mới! Nhánh `beta` của repository Rust được tách ra từ nhánh main mà nightly sử dụng. Giờ đây, có hai bản phát hành:

```text
nightly: * - - * - - *
                     |
beta:                *
```

Hầu hết người dùng Rust không chủ động dùng các bản phát hành beta, nhưng họ chạy test với beta trong hệ thống CI của mình để giúp Rust phát hiện các lỗi hồi quy (regression) có thể có. Trong lúc đó, vẫn có một bản phát hành nightly mỗi đêm:

```text
nightly: * - - * - - * - - * - - *
                     |
beta:                *
```

Giả sử phát hiện ra một lỗi hồi quy. Thật may là chúng ta đã có chút thời gian để test bản phát hành beta trước khi lỗi hồi quy lẻn vào một bản phát hành stable! Bản sửa được áp dụng vào nhánh main, nhờ đó nightly được sửa, rồi bản sửa được backport sang nhánh `beta`, và một bản phát hành beta mới được tạo ra:

```text
nightly: * - - * - - * - - * - - * - - *
                     |
beta:                * - - - - - - - - *
```

Sáu tuần sau khi bản beta đầu tiên được tạo, đã đến lúc phát hành stable! Nhánh `stable` được tạo ra từ nhánh `beta`:

```text
nightly: * - - * - - * - - * - - * - - * - * - *
                     |
beta:                * - - - - - - - - *
                                       |
stable:                                *
```

Hoan hô! Rust 1.5 đã xong! Tuy nhiên, chúng ta đã quên một điều: vì sáu tuần đã trôi qua, chúng ta cũng cần một bản beta mới cho phiên bản *tiếp theo* của Rust, 1.6. Vì vậy, sau khi `stable` tách ra khỏi `beta`, phiên bản tiếp theo của `beta` lại tách ra từ `nightly`:

```text
nightly: * - - * - - * - - * - - * - - * - * - *
                     |                         |
beta:                * - - - - - - - - *       *
                                       |
stable:                                *
```

Đây được gọi là “mô hình tàu” (train model) vì cứ mỗi sáu tuần, một bản phát hành lại “rời ga”, nhưng vẫn phải trải qua một hành trình qua kênh beta trước khi đến nơi dưới dạng một bản phát hành stable.

Rust phát hành sáu tuần một lần, đều đặn như đồng hồ. Nếu bạn biết ngày của một bản phát hành Rust, bạn có thể biết ngày của bản tiếp theo: đó là sáu tuần sau. Một khía cạnh hay của việc lên lịch phát hành mỗi sáu tuần là chuyến tàu tiếp theo sắp đến rồi. Nếu một tính năng tình cờ lỡ mất một bản phát hành cụ thể, không cần phải lo lắng: một bản khác sẽ diễn ra chỉ trong thời gian ngắn! Điều này giúp giảm áp lực phải lén đưa những tính năng có thể chưa được trau chuốt vào sát hạn chót phát hành.

Nhờ quy trình này, bạn luôn có thể thử bản build tiếp theo của Rust và tự kiểm chứng rằng việc nâng cấp lên nó là dễ dàng: nếu một bản phát hành beta không hoạt động như mong đợi, bạn có thể báo cáo cho nhóm và được sửa trước khi bản phát hành stable tiếp theo diễn ra! Lỗi hỏng hóc trong một bản phát hành beta tương đối hiếm, nhưng `rustc` vẫn là một phần mềm, và bug vẫn tồn tại.

### Thời gian bảo trì

Dự án Rust hỗ trợ phiên bản stable mới nhất. Khi một phiên bản stable mới được phát hành, phiên bản cũ sẽ hết vòng đời (end of life - EOL). Điều này có nghĩa là mỗi phiên bản được hỗ trợ trong sáu tuần.

### Các tính năng chưa ổn định

Còn một điểm cần lưu ý nữa với mô hình phát hành này: các tính năng chưa ổn định (unstable feature). Rust dùng một kỹ thuật gọi là “feature flag” để xác định những tính năng nào được bật trong một bản phát hành nhất định. Nếu một tính năng mới đang được tích cực phát triển, nó được đưa vào nhánh main, và do đó có mặt trong nightly, nhưng nằm sau một *feature flag*. Nếu bạn, với tư cách người dùng, muốn thử tính năng đang trong quá trình phát triển, bạn có thể làm vậy, nhưng bạn phải dùng một bản phát hành nightly của Rust và chú thích mã nguồn của mình bằng flag thích hợp để chọn tham gia.

Nếu bạn đang dùng một bản phát hành beta hoặc stable của Rust, bạn không thể dùng bất kỳ feature flag nào. Đây là chìa khóa cho phép chúng tôi sử dụng thực tế các tính năng mới trước khi tuyên bố chúng ổn định vĩnh viễn. Những ai muốn chọn dùng những thứ mới nhất có thể làm vậy, còn những ai muốn một trải nghiệm vững chắc như đá có thể gắn bó với stable và biết rằng code của họ sẽ không bị hỏng. Ổn định mà không trì trệ.

Cuốn sách này chỉ chứa thông tin về các tính năng stable, vì các tính năng đang phát triển vẫn đang thay đổi, và chắc chắn chúng sẽ khác đi giữa thời điểm cuốn sách này được viết và thời điểm chúng được bật trong các bản build stable. Bạn có thể tìm tài liệu cho các tính năng chỉ có trên nightly ở trên mạng.

### Rustup và vai trò của Rust Nightly

Rustup giúp việc chuyển đổi giữa các kênh phát hành khác nhau của Rust trở nên dễ dàng, ở phạm vi toàn cục hoặc theo từng dự án. Theo mặc định, bạn sẽ có Rust stable được cài đặt. Ví dụ, để cài đặt nightly:

```console
$ rustup toolchain install nightly
```

Bạn cũng có thể xem tất cả các *toolchain* (các bản phát hành của Rust và các thành phần đi kèm) mà bạn đã cài đặt bằng `rustup`. Đây là một ví dụ trên máy tính Windows của một trong các tác giả:

```powershell
> rustup toolchain list
stable-x86_64-pc-windows-msvc (default)
beta-x86_64-pc-windows-msvc
nightly-x86_64-pc-windows-msvc
```

Như bạn thấy, toolchain stable là mặc định. Hầu hết người dùng Rust dùng stable phần lớn thời gian. Có thể bạn muốn dùng stable phần lớn thời gian, nhưng dùng nightly cho một dự án cụ thể, vì bạn quan tâm đến một tính năng tiên tiến nhất. Để làm vậy, bạn có thể dùng `rustup override` trong thư mục của dự án đó để đặt toolchain nightly làm toolchain mà `rustup` nên dùng khi bạn ở trong thư mục đó:

```console
$ cd ~/projects/needs-nightly
$ rustup override set nightly
```

Giờ đây, mỗi khi bạn gọi `rustc` hoặc `cargo` bên trong *~/projects/needs-nightly*, `rustup` sẽ đảm bảo rằng bạn đang dùng Rust nightly, thay vì Rust stable mặc định của bạn. Điều này rất tiện khi bạn có nhiều dự án Rust!

### Quy trình RFC và các nhóm

Vậy làm thế nào để bạn biết về những tính năng mới này? Mô hình phát triển của Rust tuân theo một *quy trình Request For Comments (RFC)*. Nếu bạn muốn có một cải tiến trong Rust, bạn có thể viết một đề xuất, gọi là RFC.

Bất kỳ ai cũng có thể viết RFC để cải thiện Rust, và các đề xuất được xem xét và thảo luận bởi nhóm Rust, vốn bao gồm nhiều nhóm con theo chủ đề. Có một danh sách đầy đủ các nhóm [trên website của Rust](https://www.rust-lang.org/governance), bao gồm các nhóm cho từng lĩnh vực của dự án: thiết kế ngôn ngữ, triển khai compiler, hạ tầng, tài liệu, và nhiều hơn nữa. Nhóm phù hợp sẽ đọc đề xuất và các bình luận, viết một số bình luận của riêng họ, và cuối cùng, sẽ có sự đồng thuận để chấp nhận hoặc từ chối tính năng.

Nếu tính năng được chấp nhận, một issue sẽ được mở trên repository Rust, và ai đó có thể triển khai nó. Người triển khai rất có thể không phải là người đã đề xuất tính năng ban đầu! Khi phần triển khai đã sẵn sàng, nó được đưa vào nhánh main phía sau một feature gate, như chúng ta đã bàn trong phần [“Các tính năng chưa ổn định”](#unstable-features).

Sau một thời gian, khi các lập trình viên Rust dùng bản phát hành nightly đã có thể thử tính năng mới, các thành viên trong nhóm sẽ thảo luận về tính năng đó, nó đã hoạt động ra sao trên nightly, và quyết định xem nó có nên được đưa vào Rust stable hay không. Nếu quyết định là tiến lên, feature gate sẽ được gỡ bỏ, và tính năng giờ được coi là stable! Nó lên tàu để đi vào một bản phát hành stable mới của Rust.
