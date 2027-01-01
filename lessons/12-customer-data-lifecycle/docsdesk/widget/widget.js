/* DocsDesk chat widget. Plain JavaScript, no framework and nothing private in it.
   Embed: <script src="https://YOUR-HOST/widget.js" data-key="PUBLIC-KEY" defer></script>
   The public key only names the customer. The server checks the page's origin and the rate on every request. */
(function () {
  var script = document.currentScript;
  var key = script && script.dataset.key;
  if (!key) { return; }
  var host = new URL(script.src).origin;
  var visitor = "";
  try {
    visitor = sessionStorage.getItem("dd-visitor") || String(Date.now()) + Math.random().toString(36).slice(2, 8);
    sessionStorage.setItem("dd-visitor", visitor);
  } catch (e) { visitor = String(Date.now()); }

  var holder = document.createElement("div");
  var root = holder.attachShadow({ mode: "open" });
  var style = document.createElement("style");
  style.textContent =
    ".box{position:fixed;right:16px;bottom:16px;width:300px;font:14px sans-serif;background:#fff;color:#111;" +
    "border:1px solid #888;border-radius:8px;padding:8px}.log{max-height:240px;overflow:auto}" +
    ".q{font-weight:600;margin-top:6px}.s{font-size:12px;color:#555}input{width:70%}";
  var box = document.createElement("div");
  box.className = "box";
  var log = document.createElement("div");
  log.className = "log";
  var form = document.createElement("form");
  var input = document.createElement("input");
  input.maxLength = 500;
  input.placeholder = "Ask a question";
  var button = document.createElement("button");
  button.textContent = "Send";
  form.append(input, button);
  box.append(log, form);
  root.append(style, box);

  function add(cls, text) {
    var line = document.createElement("div");
    line.className = cls;
    line.textContent = text; /* text only: an answer is never inserted as HTML */
    log.append(line);
    log.scrollTop = log.scrollHeight;
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var question = input.value.trim();
    if (!question) { return; }
    input.value = "";
    add("q", question);
    fetch(host + "/api/widget/" + encodeURIComponent(key) + "/ask/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: question, visitor: visitor })
    })
      .then(function (response) { return response.json(); })
      .then(function (body) {
        add("a", body.answer || body.error || "Something went wrong.");
        (body.citations || []).forEach(function (c) { add("s", "Source: " + c.document); });
      })
      .catch(function () { add("a", "The assistant is not available right now."); });
  });
  document.body.append(holder);
})();
