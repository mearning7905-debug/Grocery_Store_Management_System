// Define your api here
var apiBaseUrl = (window.location.protocol === 'file:') ? 'http://127.0.0.1:5000' : '';

var productListApiUrl = apiBaseUrl + '/getProducts';
var uomListApiUrl = apiBaseUrl + '/getUOM';
var uomSaveApiUrl = apiBaseUrl + '/insertUOM';
var productSaveApiUrl = apiBaseUrl + '/insertProduct';
var productUpdateApiUrl = apiBaseUrl + '/updateProduct';
var productDeleteApiUrl = apiBaseUrl + '/deleteProduct';
var orderListApiUrl = apiBaseUrl + '/getAllOrders';
var orderDetailApiUrl = apiBaseUrl + '/getOrder';
var orderSaveApiUrl = apiBaseUrl + '/insertOrder';

function escapeHtml(text) {
    if (text === null || text === undefined) {
        return '';
    }
    return String(text)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

function callApi(method, url, data, onSuccess) {
    $.ajax({
        method: method,
        url: url,
        data: data
    }).done(function(msg) {
        if (typeof onSuccess === 'function') {
            onSuccess(msg);
        } else {
            window.location.reload();
        }
    }).fail(function(xhr) {
        var errorMsg = 'Request failed. Please check your input and try again.';
        if (xhr.responseJSON && xhr.responseJSON.error) {
            errorMsg = xhr.responseJSON.error;
        }
        alert(errorMsg);
    });
}

function calculateValue() {
    var total = 0;
    $("#itemsInOrder .product-item").each(function() {
        var qty = parseFloat($(this).find('.product-qty').val());
        var price = parseFloat($(this).find('.product-price').val());
        if (isNaN(qty) || qty < 0) {
            qty = 0;
        }
        if (isNaN(price) || price < 0) {
            price = 0;
        }
        var itemTotal = price * qty;
        $(this).find('.product-total').val(itemTotal.toFixed(2));
        total += itemTotal;
    });
    $("#product_grand_total").val(total.toFixed(2));
}

function recalculateGrandTotal() {
    var total = 0;
    $("#itemsInOrder .product-item").each(function() {
        var itemTotal = parseFloat($(this).find('.product-total').val());
        if (!isNaN(itemTotal) && itemTotal >= 0) {
            total += itemTotal;
        }
    });
    $("#product_grand_total").val(total.toFixed(2));
}
