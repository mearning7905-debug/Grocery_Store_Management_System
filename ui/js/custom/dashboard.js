var ordersById = {};

$(function () {
    // JSON data by API call for order table
    $.get(orderListApiUrl, function (response) {
        ordersById = {};
        if (response) {
            var table = '';
            var totalCost = 0;
            if (response.length === 0) {
                table = '<tr><td colspan="5" class="text-center">No orders placed yet. Click "New Order" to create one.</td></tr>';
            } else {
                $.each(response, function(index, order) {
                    ordersById[order.order_id] = order;
                    var orderTotal = parseFloat(order.total) || 0;
                    totalCost += orderTotal;
                    table += '<tr>' +
                        '<td>' + escapeHtml(order.datetime) + '</td>' +
                        '<td>' + escapeHtml(order.order_id) + '</td>' +
                        '<td>' + escapeHtml(order.customer_name) + '</td>' +
                        '<td>' + orderTotal.toFixed(2) + ' Rs</td>' +
                        '<td><button type="button" class="btn btn-xs btn-info view-order" data-id="' + order.order_id + '">View</button></td>' +
                        '</tr>';
                });
                table += '<tr><td colspan="3" style="text-align: end"><b>Total</b></td><td colspan="2"><b>' + totalCost.toFixed(2) + ' Rs</b></td></tr>';
            }
            $("table").find('tbody').first().empty().html(table);
        }
    });
});

$(document).on("click", ".view-order", function () {
    var orderId = $(this).data('id');
    var order = ordersById[orderId];
    if (!order) {
        return;
    }

    $("#detailOrderId").text(order.order_id);
    $("#detailCustomerName").text(order.customer_name);
    $("#detailOrderDate").text(order.datetime);

    var detailsHtml = '';
    var details = order.order_details || [];
    if (details.length === 0) {
        detailsHtml = '<tr><td colspan="4" class="text-center">No items found for this order.</td></tr>';
    } else {
        $.each(details, function(index, item) {
            var unitPrice = parseFloat(item.price_per_unit) || 0;
            var qty = parseFloat(item.quantity) || 0;
            var totalPrice = parseFloat(item.total_price) || 0;
            var unitLabel = item.uom_name ? ' / ' + escapeHtml(item.uom_name) : '';
            detailsHtml += '<tr>' +
                '<td>' + escapeHtml(item.product_name) + '</td>' +
                '<td>' + unitPrice.toFixed(2) + ' Rs' + unitLabel + '</td>' +
                '<td>' + qty + '</td>' +
                '<td>' + totalPrice.toFixed(2) + ' Rs</td>' +
                '</tr>';
        });
        detailsHtml += '<tr><td colspan="3" style="text-align: end"><b>Grand Total</b></td><td><b>' + (parseFloat(order.total) || 0).toFixed(2) + ' Rs</b></td></tr>';
    }

    $("#orderDetailsBody").empty().html(detailsHtml);
    $("#orderDetailsModal").modal('show');
});
