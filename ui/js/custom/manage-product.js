var productModal = $("#productModal");
var uomModal = $("#uomModal");
var selectedUomForEdit = null;

$(function () {
    // JSON data by API call
    $.get(productListApiUrl, function (response) {
        if (response) {
            var table = '';
            if (response.length === 0) {
                table = '<tr><td colspan="4" class="text-center">No products available. Click "Add New Product" to add one.</td></tr>';
            } else {
                $.each(response, function(index, product) {
                    var price = parseFloat(product.price_per_unit) || 0;
                    table += '<tr data-id="' + product.product_id + '" data-name="' + escapeHtml(product.name) + '" data-unit="' + product.uom_id + '" data-price="' + price + '">' +
                        '<td>' + escapeHtml(product.name) + '</td>' +
                        '<td>' + escapeHtml(product.uom_name) + '</td>' +
                        '<td>' + price.toFixed(2) + '</td>' +
                        '<td>' +
                            '<span class="btn btn-xs btn-warning edit-product" style="margin-right: 6px;">Edit</span>' +
                            '<span class="btn btn-xs btn-danger delete-product">Delete</span>' +
                        '</td></tr>';
                });
            }
            $("table").find('tbody').empty().html(table);
        }
    });
});

// Edit Product
$(document).on("click", ".edit-product", function () {
    var tr = $(this).closest('tr');
    $("#id").val(tr.data('id'));
    $("#name").val(tr.data('name'));
    $("#price").val(tr.data('price'));
    selectedUomForEdit = String(tr.data('unit'));
    productModal.find('.modal-title').text('Edit Product');
    productModal.modal('show');
});

// Save Product (Add or Update)
$("#saveProduct").on("click", function () {
    var productId = $("#id").val();
    var name = ($("#name").val() || "").trim();
    var uomId = $("#uoms").val();
    var price = parseFloat($("#price").val());

    if (!name) {
        alert("Please enter a product name.");
        $("#name").focus();
        return;
    }
    if (!uomId) {
        alert("Please select a unit of measurement.");
        $("#uoms").focus();
        return;
    }
    if (isNaN(price) || price <= 0) {
        alert("Please enter a valid price greater than 0.");
        $("#price").focus();
        return;
    }

    var requestPayload = {
        product_name: name,
        uom_id: uomId,
        price_per_unit: price
    };

    var apiUrl = productSaveApiUrl;
    if (productId && productId !== "0") {
        requestPayload.product_id = productId;
        apiUrl = productUpdateApiUrl;
    }

    callApi("POST", apiUrl, {
        'data': JSON.stringify(requestPayload)
    });
});

// Save New UOM
$("#saveUOM").on("click", function () {
    var uomName = ($("#uomName").val() || "").trim();
    if (!uomName) {
        alert("Please enter a UOM name.");
        $("#uomName").focus();
        return;
    }
    callApi("POST", uomSaveApiUrl, {
        'data': JSON.stringify({ uom_name: uomName })
    });
});

$(document).on("click", ".delete-product", function () {
    var tr = $(this).closest('tr');
    var data = {
        product_id: tr.data('id')
    };
    var isDelete = confirm("Are you sure to delete " + tr.data('name') + " item?");
    if (isDelete) {
        callApi("POST", productDeleteApiUrl, data);
    }
});

productModal.on('hide.bs.modal', function () {
    $("#id").val('0');
    $("#name, #price").val('');
    $("#uoms").val('');
    selectedUomForEdit = null;
    productModal.find('.modal-title').text('Add New Product');
});

productModal.on('show.bs.modal', function () {
    // JSON data by API call
    $.get(uomListApiUrl, function (response) {
        if (response) {
            var options = '<option value="">--Select--</option>';
            $.each(response, function(index, uom) {
                options += '<option value="' + uom.uom_id + '">' + escapeHtml(uom.uom_name) + '</option>';
            });
            $("#uoms").empty().html(options);
            if (selectedUomForEdit !== null) {
                $("#uoms").val(selectedUomForEdit);
            }
        }
    });
});

uomModal.on('hide.bs.modal', function () {
    $("#uomName").val('');
});
