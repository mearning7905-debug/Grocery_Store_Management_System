var productPrices = {};

$(function () {
    // JSON data by API call for product dropdown
    $.get(productListApiUrl, function (response) {
        productPrices = {};
        if (response) {
            var options = '<option value="">--Select--</option>';
            $.each(response, function(index, product) {
                options += '<option value="' + product.product_id + '">' + escapeHtml(product.name) + '</option>';
                productPrices[product.product_id] = parseFloat(product.price_per_unit) || 0;
            });
            $(".product-box").find("select").empty().html(options);
            // Add one initial order row automatically when the page loads
            if ($("#itemsInOrder .product-item").length === 0) {
                $("#addMoreButton").trigger("click");
            }
        }
    });
});

$("#addMoreButton").click(function () {
    var row = $(".product-box").html();
    $(".product-box-extra").append(row);
    $(".product-box-extra .remove-row").last().removeClass('hideit');
    $(".product-box-extra .product-price").last().val('0.00');
    $(".product-box-extra .product-qty").last().val('1');
    $(".product-box-extra .product-total").last().val('0.00');
});

$(document).on("click", ".remove-row", function () {
    $(this).closest('.row').remove();
    calculateValue();
});

$(document).on("change", ".cart-product", function () {
    var productId = $(this).val();
    var row = $(this).closest('.row');
    if (!productId || productPrices[productId] === undefined) {
        row.find('.product-price').val('0.00');
    } else {
        row.find('.product-price').val(productPrices[productId].toFixed(2));
    }
    calculateValue();
});

$(document).on("input change", ".product-qty, .product-price", function () {
    calculateValue();
});

$(document).on("input change", ".product-total", function () {
    recalculateGrandTotal();
});

$("#saveOrder").on("click", function () {
    var customerName = ($("#customerName").val() || "").trim();
    if (!customerName) {
        alert("Please enter the customer name.");
        $("#customerName").focus();
        return;
    }

    var rows = $("#itemsInOrder .product-item");
    if (rows.length === 0) {
        alert("Please add at least one product to the order.");
        return;
    }

    var orderDetails = [];
    var validationError = null;

    rows.each(function(index) {
        var row = $(this);
        var productId = row.find('.cart-product').val();
        var qty = parseFloat(row.find('.product-qty').val());
        var price = parseFloat(row.find('.product-price').val());
        var itemTotal = parseFloat(row.find('.product-total').val());

        if (!productId || productPrices[productId] === undefined) {
            validationError = "Row " + (index + 1) + ": Please select a valid product.";
            row.find('.cart-product').focus();
            return false;
        }
        if (isNaN(qty) || qty <= 0) {
            validationError = "Row " + (index + 1) + ": Quantity must be greater than 0.";
            row.find('.product-qty').focus();
            return false;
        }
        if (isNaN(price) || price < 0) {
            validationError = "Row " + (index + 1) + ": Price must be 0 or greater.";
            row.find('.product-price').focus();
            return false;
        }
        if (isNaN(itemTotal) || itemTotal < 0) {
            validationError = "Row " + (index + 1) + ": Item total must be 0 or greater.";
            row.find('.product-total').focus();
            return false;
        }

        orderDetails.push({
            product_id: productId,
            quantity: qty,
            total_price: itemTotal
        });
    });

    if (validationError) {
        alert(validationError);
        return;
    }

    var grandTotal = parseFloat($("#product_grand_total").val());
    if (isNaN(grandTotal) || grandTotal < 0) {
        alert("Grand total is invalid.");
        return;
    }

    var requestPayload = {
        customer_name: customerName,
        grand_total: grandTotal.toFixed(2),
        order_details: orderDetails
    };

    callApi("POST", orderSaveApiUrl, {
        'data': JSON.stringify(requestPayload)
    }, function() {
        window.location.href = 'index.html';
    });
});
