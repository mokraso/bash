# Load on ubuntu
Mỗi khi khởi động terminal mới, hãy chạy:

```bash
source ~/.local/data/mokraso-bash/alias.sh
source ~/.local/data/mokraso-bash/git-alias.sh
source ~/.local/data/mokraso-bash/fzf-alias.sh
```

> Lưu ý: `ff` được định nghĩa ở cả `alias.sh` (xóa history) và `fzf-alias.sh` (tìm file). File source sau sẽ ghi đè file trước.

# Hướng dẫn dùng

`[x]` = tùy chọn, `<x>` = bắt buộc.

## alias.sh

| Lệnh | Công dụng | Param |
|---|---|---|
| `cc` | `claude --dangerously-skip-permissions` | - |
| `yank` | Copy stdin vào clipboard (bỏ xuống dòng): `cmd \| yank` | - |
| `lmp3` | Phát ngẫu nhiên mp3 trong `$d/lai-2-temp` | - |
| `cu` | Vào custom ubuntu | - |
| `calc <expr>` | Tính biểu thức, in số dạng `1.234.567` | `calc 1500*3` |
| `lssm [n]` | SSM vào EC2 thứ n trong danh sách | `n` mặc định 1 |
| `snip` | Bật/tắt icon Snipaste trên tray | - |
| `epoch [ts]` | Đổi epoch (giây hoặc ms) sang UTC/UTC+7 | không truyền = hiện tại |
| `pyac [n]` | Activate venv: `.venv` ở thư mục hiện tại, không có thì venv mặc định | `n` = chọn venv theo số thứ tự |
| `dstats` | Đếm container Docker, bảng RAM/CPU + port publish của các container đang chạy kèm tổng | - |
| `ff` | Chạy `clear-history.sh` (xóa history, xóa session Claude) | - |

## git-alias.sh

> Lưu ý: `1` = nhánh `main`, `2` = nhánh `staging` (xem `GIT_BRANCHES` trong `git-alias.sh`).

| Lệnh | Công dụng | Param |
|---|---|---|
| `gitp` | Pull `origin` theo branch hiện tại | - |
| `gita "<msg>" [0]` | `add -A` + commit (ký GPG) + push. Chặn push `staging` và commit >10 file. CLAUDE.md bị bỏ qua trừ khi có `.git/allow-claude.log` | `<msg>` commit message; `0` = không push |
| `gitconfig [i]` | Set user/email/GPG key cho repo hiện tại | `i`: 0 = công ty, 1 = cá nhân (mặc định 1) |
| `gitb` | Copy tên branch hiện tại vào clipboard | - |
| `gits` | Status ngắn + thống kê changed/added/deleted | - |
| `gitc <1\|2\|-\|-b name\|branch>` | `1` main + pull, `2` staging + pull, `-` branch trước, `-b <name>` tạo branch mới, `<branch>` checkout | không param = in hướng dẫn |
| `gitd [args]` | `git diff` hiển thị 2 dòng cũ/mới, nền đỏ/xanh, tô đậm từ thay đổi, có số dòng | nhận mọi tham số của `git diff` (`--staged`, `<file>`...) |
| `gitmr [1\|2]` | In link (ctrl+click) và tự mở trên trình duyệt trang tạo merge request từ branch hiện tại, đọc từ `git remote -v` | Không tham số: in 2 dòng link (main màu xanh, staging màu vàng); `1`: chỉ link target `main`; `2`: chỉ link target `staging` |

## fzf-alias.sh

Cần: `fzf`, `git`, `bat` (tùy chọn), `docker`, `kubectl`. Phím chung: `alt-j`/`alt-k` cuộn preview, `ctrl-/` bật/tắt preview.

| Lệnh | Công dụng | Param |
|---|---|---|
| `ff` | Chọn file (có preview) rồi mở bằng `$EDITOR` | - |
| `fcd` | Chọn thư mục rồi `cd` | - |
| `gcof` | Chọn branch (local/remote) rồi switch | - |
| `glogf` | Duyệt commit toàn repo, Enter xem `git show` | - |
| `glogfile [file]` | Lịch sử 1 file (theo dõi cả đổi tên), preview diff cùng màu `gitd`. Enter xem commit, `ctrl-y` copy hash | `file`: không truyền thì chọn bằng fzf |
| `dlogs [name]` | Chọn container rồi `docker logs -f` | `name` = bỏ qua fzf, theo dõi log container đó |
| `klogs [name]` | Chọn pod rồi `kubectl logs -f` | `name` = bỏ qua fzf, theo dõi log pod đó |
| `kns` | Chọn namespace rồi set cho context hiện tại | - |

## screen

Script Python (GNOME/Mutter, qua D-Bus) bật/tắt màn hình laptop (`eDP-1`) khi đang cắm màn hình ngoài (`DP-2`). Cấu hình áp dụng tạm thời (mất khi đăng xuất/khởi động lại).

Cài đặt: copy vào `~/.local/bin` (cần `chmod +x`, và `~/.local/bin` nằm trong `PATH`):

```bash
cp ~/.local/data/mokraso-bash/screen ~/.local/bin/
chmod +x ~/.local/bin/screen
```

Sử dụng:

| Lệnh | Công dụng |
|---|---|
| `screen on` | Bật màn hình laptop, đặt bên trái màn hình ngoài (màn ngoài là màn hình chính) |
| `screen off` | Tắt màn hình laptop, chỉ dùng màn hình ngoài |
