function getExpenseCategoryForStockCat(stockCat) {
    if (stockCat === "مستلزمات تعقيم (CSSD)") return "المرافق والكهرباء والتكييف";
    return "التشغيل الطبي والمستهلكات";
  }

  function getCostCenterForStockCat(stockCat) {
    if (stockCat === "صيدلية - أدوية") return "العيادات الخارجية (6 عيادات)";
    if (stockCat === "مستلزمات طبية وجراحية") return "غرف العمليات (3 غرف)";
    if (stockCat === "مستهلكات معمل وأشعة") return "الأشعة والمعمل والطوارئ";
    if (stockCat === "مستلزمات تعقيم (CSSD)") return "الإدارة العامة والمرافق";
    return "الإدارة العامة والمرافق";
  }

  function receivePO(poId) {
    const po = state.purchaseOrders.find(p => p.id === poId);
    if (!po || po.status === "مستلم") return;

    const item = state.stock.find(i => i.id === po.itemId);
    const sup = state.suppliers.find(s => s.id === po.supplierId);
    const totalCost = Number(po.qty || 0) * Number(po.unitCost || 0);

    if (item) {
      item.qty += po.qty;
      if (po.unitCost > 0) item.price = po.unitCost;
    }

    po.status = "مستلم";

    if (totalCost > 0) {
      state.erpExpenses = state.erpExpenses || [];
      const itemName = item ? item.name : "صنف مخزني";
      const supName = sup ? sup.name : "مورد";
      const stockCat = item ? item.cat : "مستلزمات طبية وجراحية";

      state.erpExpenses.unshift({
        id: `EXP-${301 + state.erpExpenses.length + Math.floor(Math.random() * 50)}`,
        title: `توريد مخزون (${po.id}): ${itemName} — ${supName} (${po.qty})`,
        cat: getExpenseCategoryForStockCat(stockCat),
        center: getCostCenterForStockCat(stockCat),
        date: new Date().toLocaleDateString("ar-EG"),
        amount: totalCost,
        status: "مدفوع"
      });
    }

    save();
  }