from app.cfo_intelligence import KPI_CATALOG,KPI_DESCRIPTIONS,flatten_kpi_catalog,demo_metrics,format_metric,outlook_table
def test_kpi_library_is_complete():
 m=demo_metrics();names=[n for v in KPI_CATALOG.values() for n,_ in v];assert len(names)>=25 and all(n in m for n in names)
def test_outlook_and_formats():
 assert len(outlook_table())>=4 and 'Cr' in format_metric('Revenue',100_000_000) and '%' in format_metric('Gross margin',.42)
def test_kpi_catalog_description_mapping():
 assert flatten_kpi_catalog(KPI_CATALOG)==KPI_DESCRIPTIONS
 assert KPI_DESCRIPTIONS['Revenue']=='Total income from operations'
