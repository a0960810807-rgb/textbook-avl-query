import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

DATA_FILE = "books_data.txt"


class AVLNode:
    def __init__(self, book_id, title, category, is_available, borrower):
        self.book_id = book_id
        self.title = title
        self.category = category
        self.is_available = is_available
        self.borrower = borrower
        self.height = 1
        self.left = None
        self.right = None


class BookAVLTree:
    def __init__(self):
        self.root = None

    def _height(self, node):
        return 0 if node is None else node.height

    def _balance(self, node):
        return 0 if node is None else self._height(node.left) - self._height(node.right)

    def _update(self, node):
        if node is not None:
            lh = self._height(node.left)
            rh = self._height(node.right)
            node.height = 1 + (lh if lh > rh else rh)

    def _rotate_right(self, y):
        x = y.left
        t2 = x.right
        x.right = y
        y.left = t2
        self._update(y)
        self._update(x)
        return x

    def _rotate_left(self, x):
        y = x.right
        t2 = y.left
        y.left = x
        x.right = t2
        self._update(x)
        self._update(y)
        return y

    def _rebalance(self, node):
        if node is None:
            return None
        self._update(node)
        bal = self._balance(node)

        if bal > 1:
            if self._balance(node.left) < 0:
                node.left = self._rotate_left(node.left)
            return self._rotate_right(node)

        if bal < -1:
            if self._balance(node.right) > 0:
                node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        return node

    def _insert(self, node, book_id, title, category, is_available, borrower):
        if node is None:
            return AVLNode(book_id, title, category, is_available, borrower)

        if book_id < node.book_id:
            node.left = self._insert(node.left, book_id, title, category, is_available, borrower)
        elif book_id > node.book_id:
            node.right = self._insert(node.right, book_id, title, category, is_available, borrower)
        else:
            if title != "":
                node.title = title
            if category != "":
                node.category = category
            node.is_available = is_available
            node.borrower = borrower
            return node

        return self._rebalance(node)

    def insert_node(self, book_id, title, category, is_available, borrower):
        if not book_id:
            return
        safe_cat = category.strip() if category and category.strip() else "一般"
        safe_borrower = "NONE" if is_available else (borrower.strip() if borrower and borrower.strip() else "NONE")
        self.root = self._insert(self.root, book_id, title, safe_cat, is_available, safe_borrower)

    def search(self, book_id):
        curr = self.root
        while curr is not None:
            if book_id == curr.book_id:
                return curr
            curr = curr.left if book_id < curr.book_id else curr.right
        return None

    def find_books(self, keyword="", category="ALL"):
        kw = (keyword or "").strip().lower()
        cat = (category or "ALL").strip()
        matches = []
        for b in self.inorder_list():
            match_cat = (cat == "ALL" or cat == "" or b["category"] == cat)
            match_kw = (
                kw == ""
                or kw in b["book_id"].lower()
                or kw in b["title"].lower()
                or kw in b["category"].lower()
            )
            if match_cat and match_kw:
                matches.append(b)
        return matches

    def inorder_list(self):
        result = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node, result):
        if node is None:
            return
        self._inorder(node.left, result)
        result.append({
            "book_id": node.book_id,
            "title": node.title,
            "category": node.category,
            "is_available": node.is_available,
            "borrower": node.borrower
        })
        self._inorder(node.right, result)

    def save_to_file(self, filename):
        books = self.inorder_list()
        f = open(filename, "w", encoding="utf-8")
        for b in books:
            avail_str = "1" if b["is_available"] else "0"
            safe_title = b["title"].replace("|", " ")
            safe_cat = b["category"].replace("|", " ")
            safe_borrower = b["borrower"].replace("|", " ")
            f.write(f"{b['book_id']}|{safe_title}|{safe_cat}|{avail_str}|{safe_borrower}\n")
        f.close()

    def load_from_file(self, filename):
        try:
            f = open(filename, "r", encoding="utf-8")
            lines = f.readlines()
            f.close()
            loaded_any = False
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("|")
                if len(parts) == 5:
                    book_id = parts[0].strip().upper()
                    title = parts[1].strip()
                    category = parts[2].strip() or "一般"
                    is_available = (parts[3].strip() == "1")
                    borrower = parts[4].strip() or "NONE"
                    if book_id:
                        self.insert_node(book_id, title, category, is_available, borrower)
                        loaded_any = True
                elif len(parts) == 4:
                    book_id = parts[0].strip().upper()
                    title = parts[1].strip()
                    is_available = (parts[2].strip() == "1")
                    borrower = parts[3].strip() or "NONE"
                    if book_id:
                        self.insert_node(book_id, title, "一般", is_available, borrower)
                        loaded_any = True
            return loaded_any
        except FileNotFoundError:
            return False


avl = BookAVLTree()

if not avl.load_from_file(DATA_FILE):
    avl.insert_node("BK105", "資料結構", "理工", False, "s112156001@gm.nkust.edu.tw")
    avl.insert_node("BK102", "微積分", "理工", True, "NONE")
    avl.insert_node("BK108", "線性代數", "理工", False, "s112156002@gm.nkust.edu.tw")
    avl.insert_node("BK101", "普通物理", "理工", True, "NONE")
    avl.insert_node("BK103", "電路學", "理工", False, "s112156003@gm.nkust.edu.tw")
    avl.insert_node("BK110", "史記選讀", "歷史", True, "NONE")
    avl.save_to_file(DATA_FILE)


HTML_PAGE = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <meta charset="UTF-8">
  <title>校園二手教科書交換平台</title>
  <style>
    body { font-family: "Microsoft JhengHei", sans-serif; background: #f1f5f9; padding: 25px; color: #0f172a; }
    .box { max-width: 900px; margin: auto; background: #fff; padding: 24px; border-radius: 10px; box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
    h1 { font-size: 22px; margin-top: 0; border-bottom: 2px solid #e2e8f0; padding-bottom: 10px; }
    .panel { background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 15px; margin-top: 16px; }
    .panel-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
    .panel-head h3 { margin: 0; }
    .row { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 10px; margin-top: 10px; }
    input, select, button { padding: 8px 12px; font-size: 14px; border-radius: 6px; border: 1px solid #94a3b8; }
    input, select { flex: 1; min-width: 140px; background: #fff; }
    .filter-select { flex: 0 0 auto; min-width: 150px; }
    button { background: #2563eb; color: #fff; border: none; font-weight: bold; cursor: pointer; }
    button:hover { background: #1d4ed8; }
    .badge { display: inline-block; padding: 2px 8px; border-radius: 999px; background: #dbeafe; color: #1e40af; font-size: 12px; font-weight: bold; }
    .msg { margin-top: 10px; padding: 12px; border-radius: 6px; background: #e2e8f0; font-weight: bold; line-height: 1.6; }
    .match-item { font-weight: normal; margin-top: 4px; }
    table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 14px; }
    th, td { border: 1px solid #cbd5e1; padding: 8px 10px; text-align: left; }
    th { background: #e2e8f0; }
  </style>
</head>
<body>
<div class="box">
  <h1>📚 校園二手教科書交換平台</h1>

  <div class="panel">
    <h3>1. 書籍查詢（書號 / 書名關鍵字 / 分類尋找）</h3>
    <div class="row">
      <input type="text" id="qKeyword" placeholder="輸入書名或書號，例如：史記、微積分、BK105" onkeydown="if(event.key==='Enter') searchBooks()">
      <select id="qCategory" class="filter-select" onchange="searchBooks()">
        <option value="ALL">全部分類</option>
      </select>
      <input type="text" id="qBorrowerEmail" placeholder="借書人 Gmail 帳號（查到已借出自動填入）">
      <button type="button" onclick="searchBooks()">尋找</button>
    </div>
    <div id="qResult" class="msg">請輸入書名／書號或選擇分類後按「尋找」</div>
  </div>

  <div class="panel">
    <div class="panel-head">
      <h3>2. 書庫總覽（依書號中序走訪排序）</h3>
      <select id="catFilter" class="filter-select" onchange="syncFromOverviewFilter()">
        <option value="ALL">全部分類</option>
      </select>
    </div>
    <table>
      <thead>
        <tr><th>書號</th><th>書名</th><th>分類</th><th>狀態</th><th>借書人 Gmail</th></tr>
      </thead>
      <tbody id="tbody"></tbody>
    </table>
  </div>
</div>

<script>
let allBooks = [];

function autofillBorrowerEmail(email) {
  const input = document.getElementById("qBorrowerEmail");
  if (email && email !== "NONE") {
    input.value = email;
  }
}

function formatSingleBook(b) {
  if (b.is_available) {
    return "【在架上】" + b.book_id + "｜" + b.title + "（分類：" + b.category + "）目前可借閱";
  }
  return "【已借出】" + b.book_id + "｜" + b.title + "（分類：" + b.category + "）借書人 Gmail：" + b.borrower;
}

async function searchBooks() {
  const kw = document.getElementById("qKeyword").value.trim();
  const cat = document.getElementById("qCategory").value || "ALL";
  const box = document.getElementById("qResult");

  document.getElementById("catFilter").value = cat;

  try {
    const exactId = kw.toUpperCase();
    if (kw && /^[A-Za-z0-9_-]+$/.test(kw) && cat === "ALL") {
      const exactRes = await fetch("/api/query?id=" + encodeURIComponent(exactId));
      const exactData = await exactRes.json();
      if (exactData.found) {
        if (!exactData.is_available) {
          autofillBorrowerEmail(exactData.borrower);
        }
        box.innerHTML = "";
        box.textContent = formatSingleBook(exactData);
        renderTable([exactData]);
        return;
      }
    }

    const url = "/api/search?q=" + encodeURIComponent(kw) + "&category=" + encodeURIComponent(cat);
    const res = await fetch(url);
    const data = await res.json();
    const matches = data.books || [];

    box.innerHTML = "";
    if (matches.length === 0) {
      box.textContent = "查無符合條件的書籍（關鍵字：" + (kw || "無") + "｜分類：" + (cat === "ALL" ? "全部分類" : cat) + "）。";
      renderTable([]);
      return;
    }

    const firstBorrowed = matches.find(b => !b.is_available && b.borrower && b.borrower !== "NONE");
    if (firstBorrowed) {
      autofillBorrowerEmail(firstBorrowed.borrower);
    }

    const titleLine = document.createElement("div");
    titleLine.textContent = "找到 " + matches.length + " 本符合的書籍：";
    box.appendChild(titleLine);

    for (const b of matches) {
      const line = document.createElement("div");
      line.className = "match-item";
      line.textContent = "• " + formatSingleBook(b);
      box.appendChild(line);
    }

    renderTable(matches);
  } catch (err) {
    box.textContent = "連線失敗，請確認 Python 伺服器視窗仍在執行。";
  }
}

function updateCategorySelects(books) {
  const selects = [document.getElementById("qCategory"), document.getElementById("catFilter")];
  const prevVal = selects[0].value || selects[1].value || "ALL";
  const categories = [];
  for (const b of books) {
    if (b.category && !categories.includes(b.category)) {
      categories.push(b.category);
    }
  }
  categories.sort();

  for (const sel of selects) {
    sel.innerHTML = "";
    const optAll = document.createElement("option");
    optAll.value = "ALL";
    optAll.textContent = "全部分類";
    sel.appendChild(optAll);

    for (const cat of categories) {
      const opt = document.createElement("option");
      opt.value = cat;
      opt.textContent = cat;
      sel.appendChild(opt);
    }
    sel.value = (prevVal === "ALL" || categories.includes(prevVal)) ? prevVal : "ALL";
  }
}

function syncFromOverviewFilter() {
  const cat = document.getElementById("catFilter").value || "ALL";
  document.getElementById("qCategory").value = cat;
  searchBooks();
}

function renderTable(books) {
  const tbody = document.getElementById("tbody");
  tbody.innerHTML = "";
  for (const b of books) {
    const tr = document.createElement("tr");

    const tdId = document.createElement("td");
    tdId.innerHTML = "<b>" + b.book_id + "</b>";

    const tdTitle = document.createElement("td");
    tdTitle.textContent = b.title;

    const tdCat = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = "badge";
    badge.textContent = b.category || "一般";
    tdCat.appendChild(badge);

    const tdStatus = document.createElement("td");
    tdStatus.textContent = b.is_available ? "在架上" : "已借出";

    const tdBorrower = document.createElement("td");
    tdBorrower.textContent = b.is_available ? "-" : b.borrower;

    tr.appendChild(tdId);
    tr.appendChild(tdTitle);
    tr.appendChild(tdCat);
    tr.appendChild(tdStatus);
    tr.appendChild(tdBorrower);
    tbody.appendChild(tr);
  }
}

async function loadInitial() {
  const params = new URLSearchParams(window.location.search);
  const presetBorrower = (params.get("borrower") || "").trim();
  if (presetBorrower) {
    autofillBorrowerEmail(presetBorrower);
  }

  try {
    const res = await fetch("/api/list");
    const data = await res.json();
    allBooks = data.books || [];
    updateCategorySelects(allBooks);
    renderTable(allBooks);
  } catch (err) {
    document.getElementById("qResult").textContent = "無法載入書單，請確認已執行 Python 程式並前往 http://127.0.0.1:8000";
  }
}

loadInitial();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, obj, code=200):
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            raw = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        elif parsed.path == "/api/query":
            qs = parse_qs(parsed.query)
            book_id = qs.get("id", [""])[0].strip().upper()
            node = avl.search(book_id)
            if node is None:
                self._send_json({"found": False, "book_id": book_id})
            else:
                self._send_json({
                    "found": True,
                    "book_id": node.book_id,
                    "title": node.title,
                    "category": node.category,
                    "is_available": node.is_available,
                    "borrower": node.borrower
                })
        elif parsed.path == "/api/search":
            qs = parse_qs(parsed.query)
            kw = qs.get("q", [""])[0].strip()
            cat = qs.get("category", ["ALL"])[0].strip() or "ALL"
            matches = avl.find_books(keyword=kw, category=cat)
            self._send_json({"books": matches})
        elif parsed.path == "/api/list":
            self._send_json({"books": avl.inorder_list()})
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", 8000))
    server = HTTPServer((0000, port), Handler)
    print(f"伺服器已啟動！請打開瀏覽器前往： http://127.0.0.1:{port}")
    server.serve_forever()
