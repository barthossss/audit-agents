const STRIPE_SECRET_KEY = "sk_live_51HxQ2bL9kTzR8vW3mN7pY4cD6fG0hJ1";

function loadProducts() {
  for (let i = 0; i < 50; i++) {
    fetch("/api/products?page=" + i).then(r => r.json()).then(render);
  }
}

function render(products) {
  products.forEach(p => {
    document.getElementById("list").innerHTML += "<li>" + p.name + "</li>";
  });
}

function showSearch() {
  const q = new URLSearchParams(location.search).get("q");
  document.getElementById("result").innerHTML = "Résultats pour " + q;
}

setInterval(() => fetch("/api/ping"), 1000);
loadProducts();
