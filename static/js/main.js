document.addEventListener("DOMContentLoaded", () => {
  const mobileToggle = document.querySelector(".js-mobile-menu-toggle");
  const mobileDrawer = document.getElementById("mobile-nav-drawer");

  const cartDrawer = document.getElementById("cart-drawer");
  const cartBackdrop = document.getElementById("cart-backdrop");
  const cartItemsList = document.getElementById("cart-items-list");
  const cartEmptyState = document.getElementById("cart-empty-state");
  const cartCheckoutForm = document.getElementById("cart-checkout-form");
  const cartOrderSuccess = document.getElementById("cart-order-success");
  const cartSubtotalValue = document.getElementById("cart-subtotal-value");
  const orderTypeSelect = document.getElementById("checkout-order-type");
  const addressInput = document.getElementById("checkout-address");
  const checkoutError = document.getElementById("checkout-error");
  const checkoutSubmitBtn = document.getElementById("checkout-submit-btn");
  const toastBanner = document.getElementById("toast-banner");

  let toastTimer = null;

  function showToast(message) {
    if (!toastBanner) return;
    toastBanner.textContent = message;
    toastBanner.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      toastBanner.hidden = true;
    }, 2600);
  }

  // Mobile Menu Toggle
  if (mobileToggle && mobileDrawer) {
    mobileToggle.addEventListener("click", () => {
      const isOpen = !mobileDrawer.hidden;
      mobileDrawer.hidden = isOpen;
      mobileToggle.setAttribute("aria-expanded", String(!isOpen));
    });

    document.querySelectorAll(".js-close-mobile-nav").forEach((el) => {
      el.addEventListener("click", () => {
        mobileDrawer.hidden = true;
        mobileToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // Cart Drawer Open / Close
  function openCartDrawer() {
    if (!cartDrawer || !cartBackdrop) return;
    cartOrderSuccess.hidden = true;
    cartBackdrop.hidden = false;
    cartDrawer.classList.add("is-open");
    cartDrawer.setAttribute("aria-hidden", "false");
    loadCart();
  }

  function closeCartDrawer() {
    if (!cartDrawer || !cartBackdrop) return;
    cartDrawer.classList.remove("is-open");
    cartDrawer.setAttribute("aria-hidden", "true");
    cartBackdrop.hidden = true;
  }

  document.querySelectorAll(".js-open-cart").forEach((btn) => {
    btn.addEventListener("click", openCartDrawer);
  });

  document.querySelectorAll(".js-close-cart").forEach((btn) => {
    btn.addEventListener("click", closeCartDrawer);
  });

  if (cartBackdrop) {
    cartBackdrop.addEventListener("click", closeCartDrawer);
  }

  function updateCartBadges(count) {
    document.querySelectorAll(".js-cart-count").forEach((badge) => {
      badge.textContent = String(count);
      if (
        badge.classList.contains("cart-pill-count") ||
        badge.classList.contains("cart-pill-count-mobile")
      ) {
        badge.classList.toggle("is-hidden", count === 0);
      }
    });
  }

  function renderCart(cart) {
    updateCartBadges(cart.total_items || 0);
    if (!cartItemsList || !cartEmptyState || !cartCheckoutForm) return;

    if (!cart.items || cart.items.length === 0) {
      cartItemsList.innerHTML = "";
      cartEmptyState.hidden = !cartOrderSuccess.hidden;
      cartCheckoutForm.hidden = true;
      return;
    }

    cartEmptyState.hidden = true;
    cartOrderSuccess.hidden = true;
    cartCheckoutForm.hidden = false;
    cartSubtotalValue.textContent = cart.formatted_subtotal || "₹ 0";

    cartItemsList.innerHTML = cart.items
      .map(
        (item) => `
        <div class="cart-item-row">
          <img class="cart-item-thumb" src="${item.image_url}" alt="${item.name}" />
          <div class="cart-item-info">
            <div class="cart-item-name">${item.name}</div>
            <div class="cart-item-price">${item.formatted_price} × ${item.quantity} = <strong>${item.formatted_line_total}</strong></div>
          </div>
          <div class="cart-item-controls">
            <button type="button" class="cart-qty-btn js-cart-qty" data-dish-id="${item.dish_id}" data-qty="${item.quantity - 1}" aria-label="Decrease ${item.name}">−</button>
            <span class="cart-qty-val">${item.quantity}</span>
            <button type="button" class="cart-qty-btn js-cart-qty" data-dish-id="${item.dish_id}" data-qty="${item.quantity + 1}" aria-label="Increase ${item.name}">+</button>
          </div>
        </div>
      `
      )
      .join("");

    cartItemsList.querySelectorAll(".js-cart-qty").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const dishId = Number(btn.dataset.dishId);
        const qty = Number(btn.dataset.qty);
        await updateCartItem(dishId, qty);
      });
    });
  }

  async function loadCart() {
    try {
      const res = await fetch("/api/cart");
      if (!res.ok) return;
      const data = await res.json();
      renderCart(data);
    } catch (err) {
      console.error("Failed to fetch cart:", err);
    }
  }

  async function addToCart(dishId, quantity, dishName) {
    try {
      const res = await fetch("/api/cart/add", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ dish_id: dishId, quantity }),
      });
      const data = await res.json();
      if (!res.ok) {
        showToast(data.error || "Could not add dish.");
        return;
      }
      renderCart(data.cart);
      showToast(`Added ${quantity} × ${dishName} to your tray`);
    } catch (err) {
      showToast("Network error while adding to tray.");
    }
  }

  async function updateCartItem(dishId, quantity) {
    try {
      const res = await fetch("/api/cart/update", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ dish_id: dishId, quantity }),
      });
      if (!res.ok) return;
      const data = await res.json();
      renderCart(data.cart);
    } catch (err) {
      console.error("Failed to update cart item:", err);
    }
  }

  // Dish Card Add to Cart Buttons
  document.querySelectorAll(".js-add-to-cart").forEach((btn) => {
    btn.addEventListener("click", () => {
      const dishId = Number(btn.dataset.dishId);
      const dishName = btn.dataset.dishName || "Dish";
      addToCart(dishId, 1, dishName);
    });
  });

  // Dish Detail Quantity Selector & Add Button
  const qtyDisplay = document.getElementById("detail-qty-value");
  const qtyMinus = document.querySelector(".js-qty-minus");
  const qtyPlus = document.querySelector(".js-qty-plus");
  const detailAddBtn = document.querySelector(".js-detail-add-to-cart");

  if (qtyDisplay && qtyMinus && qtyPlus) {
    let currentQty = 1;
    const syncQty = (next) => {
      currentQty = Math.max(1, Math.min(25, next));
      qtyDisplay.textContent = String(currentQty);
      qtyDisplay.dataset.qty = String(currentQty);
    };
    qtyMinus.addEventListener("click", () => syncQty(currentQty - 1));
    qtyPlus.addEventListener("click", () => syncQty(currentQty + 1));

    if (detailAddBtn) {
      detailAddBtn.addEventListener("click", () => {
        const dishId = Number(detailAddBtn.dataset.dishId);
        const dishName = detailAddBtn.dataset.dishName || "Dish";
        addToCart(dishId, currentQty, dishName);
      });
    }
  }

  // Menu Page: Category Pill Active State & Diet Filter
  const categoryPills = document.querySelectorAll(".js-category-pill");
  categoryPills.forEach((pill) => {
    pill.addEventListener("click", () => {
      categoryPills.forEach((p) => p.classList.remove("is-active"));
      pill.classList.add("is-active");
    });
  });

  const dietButtons = document.querySelectorAll(".js-diet-filter");
  if (dietButtons.length > 0) {
    dietButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const diet = btn.dataset.diet;
        dietButtons.forEach((b) => b.classList.remove("is-active"));
        btn.classList.add("is-active");

        document.querySelectorAll(".menu-category-section").forEach((section) => {
          let visibleCount = 0;
          section.querySelectorAll(".dish-card").forEach((card) => {
            const matches = diet === "ALL" || card.dataset.diet === diet;
            card.style.display = matches ? "" : "none";
            if (matches) visibleCount += 1;
          });
          section.style.display = visibleCount > 0 ? "" : "none";
        });
      });
    });
  }

  // Checkout Order Type & Form Submission
  if (orderTypeSelect && addressInput) {
    orderTypeSelect.addEventListener("change", () => {
      const needsAddress = orderTypeSelect.value === "Delivery";
      addressInput.hidden = !needsAddress;
      addressInput.required = needsAddress;
    });
  }

  if (cartCheckoutForm) {
    cartCheckoutForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      checkoutError.hidden = true;
      checkoutSubmitBtn.disabled = true;
      checkoutSubmitBtn.textContent = "Placing order...";

      const payload = {
        customer_name: document.getElementById("checkout-name").value.trim(),
        customer_phone: document.getElementById("checkout-phone").value.trim(),
        order_type: orderTypeSelect.value,
        delivery_address: addressInput.value.trim(),
        notes: document.getElementById("checkout-notes").value.trim(),
      };

      try {
        const res = await fetch("/api/orders", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok) {
          checkoutError.textContent = data.error || "Unable to place order.";
          checkoutError.hidden = false;
          return;
        }

        cartItemsList.innerHTML = "";
        cartCheckoutForm.hidden = true;
        cartEmptyState.hidden = true;
        document.getElementById("success-order-code").textContent = data.order_code;
        document.getElementById("success-order-total").textContent = `₹ ${Math.round(data.total_amount)}`;
        cartOrderSuccess.hidden = false;
        updateCartBadges(0);
        cartCheckoutForm.reset();
        addressInput.hidden = true;
      } catch (err) {
        checkoutError.textContent = "Network error while placing order.";
        checkoutError.hidden = false;
      } finally {
        checkoutSubmitBtn.disabled = false;
        checkoutSubmitBtn.textContent = "Place Order  ↗";
      }
    });
  }
});
