from pathlib import Path
root=Path(__file__).resolve().parent.parent
js=(root/'kix-order-enhancements.js').read_text(encoding='utf-8')
css=(root/'kix-order-enhancements.css').read_text(encoding='utf-8')
for token in ('kixBulkOrderActions','kixSelectAllOrders','kixBulkComplete','kixBulkCancel','kixBulkPending',"apply('completed'","apply('cancelled'","apply('pending'",".in('id',ids)",'تحديد الظاهر','getClientRects','kix-bulk-order-actions-near-search'):
    assert token in js, f'Missing bulk order feature: {token}'
for token in ('.kix-bulk-order-actions','.kix-order-select'):
    assert token in css, f'Missing bulk order styling: {token}'
print('Bulk order status actions test passed')
