frappe.pages['spc-business-dashboa'].on_page_load = function(wrapper) {
    const page = frappe.ui.make_app_page({ parent: wrapper, title: 'Karobar Ka Haal', single_column: true });
    const root = $('<div class="spc-dashboard"></div>').appendTo(page.main);
    const escape = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    const num = n => n === null || n === undefined ? '—' : Number(n).toLocaleString('en-PK');
    const money = (n, cur) => n === null || n === undefined ? '—' : `${escape(cur || 'PKR')} ${Number(n).toLocaleString('en-PK',{minimumFractionDigits:0,maximumFractionDigits:0})}`;
    const dateText = s => s ? escape(frappe.datetime.str_to_user(s)) : '—';
    const state = { period: 'month' };
    const options = [['today','Aaj'],['month','Is Mahine'],['year','Is Saal'],['all','Sab']];

    function card(label, value, desc, tint, route) {
        return `<div class="spc-kpi ${tint}" ${route ? `data-route="${escape(route)}" tabindex="0" role="button"` : ''}>
          <div class="spc-kpi-label">${escape(label)}</div>
          <div class="spc-kpi-value">${value}</div><div class="spc-kpi-desc">${escape(desc)}</div>
        </div>`;
    }
    function section(title, body, note='') {
        return `<section class="spc-panel"><div class="spc-panel-head"><h3>${escape(title)}</h3>${note ? `<span>${escape(note)}</span>` : ''}</div>${body}</section>`;
    }
    function empty(message='Abhi koi record nahi') { return `<div class="spc-empty">${escape(message)}</div>`; }
    function paymentsTable(rows, currency) {
        if (!rows || !rows.length) return empty('Is muddat mein koi payment nahi');
        return `<div class="spc-table-scroll"><table class="spc-table"><thead><tr><th>Date</th><th>Naam</th><th>Payment</th><th class="spc-num">Raqam</th></tr></thead><tbody>${rows.map(r => {
            const incoming = r.payment_type === 'Receive';
            return `<tr data-doctype="Payment Entry" data-name="${escape(r.name)}"><td>${dateText(r.posting_date)}</td><td>${escape(r.party_name || r.party || '-')}</td><td><span class="spc-chip ${incoming ? 'green':'red'}">${incoming?'Aaye':'Diye'}</span></td><td class="spc-num">${money(incoming ? r.base_received_amount : r.base_paid_amount, currency)}</td></tr>`;
        }).join('')}</tbody></table></div>`;
    }
    function orderTable(rows, currency) {
        if (!rows || !rows.length) return empty('Is muddat mein koi order nahi');
        return `<div class="spc-table-scroll"><table class="spc-table"><thead><tr><th>Customer</th><th>Order</th><th>Date</th><th>Status</th><th class="spc-num">Total</th></tr></thead><tbody>${rows.map(r => {
          const s = String(r.status || '');
          const cls = s === 'Completed' ? 'green' : s === 'Cancelled' ? 'red' : 'amber';
          const trans = {'Completed':'Mukammal', 'Cancelled':'Cancel', 'Draft':'Draft', 'To Deliver and Bill':'Delivery & Bill Baqi', 'To Deliver':'Delivery Baqi', 'To Bill':'Bill Baqi', 'Overdue':'Late', 'Closed':'Band'};
          return `<tr data-doctype="Sales Order" data-name="${escape(r.name)}"><td>${escape(r.customer_name || '-')}</td><td>${escape(r.name)}</td><td>${dateText(r.transaction_date)}</td><td><span class="spc-chip ${cls}">${escape(trans[s] || s)}</span></td><td class="spc-num">${money(r.grand_total,currency)}</td></tr>`;
        }).join('')}</tbody></table></div>`;
    }
    function dueTable(rows, field, currency) {
        if (!rows || !rows.length) return empty('Filhaal koi baqi raqam nahi');
        return `<div class="spc-table-scroll"><table class="spc-table"><thead><tr><th>Naam</th><th>Bill</th><th class="spc-num">Baqi</th></tr></thead><tbody>${rows.map(r => `<tr><td>${escape(r[field] || '-')}</td><td>${num(r.invoices)}</td><td class="spc-num">${money(r.amount,currency)}</td></tr>`).join('')}</tbody></table></div>`;
    }
    function statuses(rows) {
        const total = rows.reduce((a,s) => a+Number(s.count||0),0) || 1;
        if (!rows.length) return empty();
        return rows.map((r,i) => `<div class="spc-status-line"><span>${escape(r.label)}</span><div class="spc-track"><div style="width:${Math.max(2,Math.min(100,100*Number(r.count||0)/total))}%;background:${['#2563eb','#10b981','#ef4444','#f59e0b','#8b5cf6','#06b6d4'][i%6]}"></div></div><strong>${num(r.count)}</strong></div>`).join('');
    }
    function render(data) {
        const c = data.currency;
        const o = data.orders;
        root.html(`
        <div class="spc-hero"><div><span class="spc-eyebrow">SAJID PAKWAN CENTER</span><h2>Karobar Ka Haal</h2><p>${escape(data.company)} · Orders, payments aur baqi raqam ek jagah</p></div>
          <div class="spc-actions"><div class="spc-period">${options.map(([v,l]) => `<button type="button" data-period="${v}" class="${state.period === v ? 'on' : ''}">${l}</button>`).join('')}</div><button type="button" class="spc-refresh">↻ Refresh</button></div></div>
        <div class="spc-kpis">
          ${card('Kitne Paise Aaye',money(data.received.amount,c),'Customers se received payments','emerald','Payment Entry')}
          ${card('Customer Se Lene Hain',money(data.pending_customer.amount,c),'Unpaid submitted sales invoices','amber','Sales Invoice')}
          ${card('Supplier Ko Dene Hain',money(data.pending_supplier.amount,c),'Unpaid submitted purchase invoices','rose','Purchase Invoice')}
          ${card('Supplier Ko De Diye',money(data.paid.amount,c),'Supplier payments','blue','Payment Entry')}
          ${card('Total Orders',num(o.total),'Is period ke sab orders','royal','Sales Order')}
          ${card('Mukammal Orders',num(o.complete),'Completed / closed','emerald','Sales Order')}
          ${card('Baqi Orders',num(o.pending),'Delivery ya billing pending','amber','Sales Order')}
          ${card('Draft / Cancel',o.draft == null ? '—' : `${num(o.draft)} / ${num(o.cancelled)}`,'Draft aur cancelled orders','slate','Sales Order')}
          ${card('Invoice Ki Sales',money(data.invoice_sales.amount,c),'Submitted sales invoices (cash nahi)','royal','Sales Invoice')}
          ${card('Payments Ki Ginti',data.received.count == null ? '—' : num(data.received.count + (data.paid.count || 0)),'Customer + supplier payment entries','blue','Payment Entry')}
          ${card('Total Customers',num(data.customer_count),'Customer records','slate','Customer')}
          ${card('Total Suppliers',num(data.supplier_count),'Supplier records','slate','Supplier')}
        </div>
        <div class="spc-layout">
          ${section('Orders Ka Status',statuses(o.statuses || []),'Is period ki ginti')}
          ${section('Haal Hi Ke Orders',orderTable(data.recent_orders,c),'Order kholo')}
          ${section('Customer Se Kitne Lene Hain',dueTable(data.customer_dues,'customer',c),'Submitted invoices')}
          ${section('Suppliers Ko Kitne Dene Hain',dueTable(data.supplier_dues,'supplier',c),'Submitted invoices')}
          <div class="spc-full">${section('Aakhri Payments', paymentsTable(data.recent_payments,c),'Customer aur supplier')}</div>
        </div>
        <p class="spc-disclaimer">${escape(data.period_note)} · Sirf submitted payments count ki gayi hain. Journal Entry aur POS direct cash movements is total mein shamil nahi. Data permissions ke mutabiq dikhaya ja raha hai.</p>`);
    }
    async function load() {
        root.html('<div class="spc-loading">Business details load ho rahi hain...</div>');
        try {
            const res = await frappe.call({method:'catering_management.dashboard.get_business_dashboard',args:{period: state.period}});
            render(res.message || {});
        } catch (err) {
            root.html('<div class="spc-error">Dashboard load nahi hua. Error details check karein aur permissions verify karein. <button type="button" class="spc-refresh">Try Again</button></div>');
            console.error('SPC dashboard error',err);
        }
    }
    root.on('click','[data-period]',function(){ state.period = this.dataset.period; load(); });
    root.on('click','.spc-refresh',load);
    root.on('click','[data-route]',function(){frappe.set_route('List',this.dataset.route);});
    root.on('keydown','[data-route]',function(e){if(e.key === 'Enter') this.click();});
    root.on('click','tr[data-doctype]',function(){frappe.set_route('Form',this.dataset.doctype,this.dataset.name);});
    wrapper.spc_reload = load;
    load();
};

frappe.pages['spc-business-dashboa'].on_page_show = function(wrapper){
    if (wrapper.spc_reload) wrapper.spc_reload();
};
