import json
import time
from playwright.sync_api import Page, CDPSession

class PerformanceMetricsCollector:
    """
    Tiện ích thu thập Web Vitals, Network Timing, DOM Nodes và Memory Heap
    sử dụng Chrome DevTools Protocol (CDP) và Browser Performance APIs.
    """

    def __init__(self, page: Page):
        self.page = page
        self.cdp: CDPSession = page.context.new_cdp_session(page)
        self.cdp.send("Performance.enable")
        self.cdp.send("DOM.enable")

    def get_web_vitals(self) -> dict:
        """Trích xuất TTFB, FCP, DOM Content Loaded, Load Event từ trình duyệt."""
        vitals = self.page.evaluate("""() => {
            const timing = window.performance.timing;
            const paintEntries = performance.getEntriesByType('paint');
            
            let fcp = 0;
            for (const entry of paintEntries) {
                if (entry.name === 'first-contentful-paint') {
                    fcp = entry.startTime;
                }
            }

            const ttfb = timing.responseStart - timing.requestStart;
            const domContentLoaded = timing.domContentLoadedEventEnd - timing.navigationStart;
            const loadEventEnd = timing.loadEventEnd > 0 ? (timing.loadEventEnd - timing.navigationStart) : 0;
            const domNodes = document.querySelectorAll('*').length;

            return {
                ttfb_ms: Math.max(0, Math.round(ttfb)),
                fcp_ms: Math.max(0, Math.round(fcp)),
                dom_content_loaded_ms: Math.max(0, Math.round(domContentLoaded)),
                load_event_ms: Math.max(0, Math.round(loadEventEnd)),
                dom_nodes_count: domNodes
            };
        }""")
        return vitals

    def get_browser_memory_metrics(self) -> dict:
        """Thu thập JS Heap Size và DOM Node count qua CDP."""
        metrics_data = self.cdp.send("Performance.getMetrics")
        metrics_dict = {m["name"]: m["value"] for m in metrics_data["metrics"]}
        
        js_heap_used_mb = metrics_dict.get("JSHeapUsedSize", 0) / (1024 * 1024)
        js_heap_total_mb = metrics_dict.get("JSHeapTotalSize", 0) / (1024 * 1024)
        nodes = metrics_dict.get("Nodes", 0)
        listeners = metrics_dict.get("JSEventListeners", 0)

        return {
            "js_heap_used_mb": round(js_heap_used_mb, 2),
            "js_heap_total_mb": round(js_heap_total_mb, 2),
            "nodes_count": int(nodes),
            "event_listeners_count": int(listeners)
        }

    def force_garbage_collection(self):
        """Ép dọn rác bộ nhớ (GC) để đo lường rò rỉ RAM chính xác."""
        try:
            self.cdp.send("HeapProfiler.enable")
            self.cdp.send("HeapProfiler.collectGarbage")
            time.sleep(0.2)
        except Exception:
            pass

    def emulate_network_conditions(self, offline: bool = False, latency: int = 0, download_kbps: int = -1, upload_kbps: int = -1):
        """Giả lập điều kiện mạng (Offline, Slow 3G, High Latency) qua CDP."""
        download_bytes = -1 if download_kbps <= 0 else int(download_kbps * 1024 / 8)
        upload_bytes = -1 if upload_kbps <= 0 else int(upload_kbps * 1024 / 8)

        self.cdp.send("Network.enable")
        self.cdp.send("Network.emulateNetworkConditions", {
            "offline": offline,
            "latency": latency,
            "downloadThroughput": download_bytes,
            "uploadThroughput": upload_bytes
        })

    def reset_network_conditions(self):
        """Khôi phục mạng về trạng thái bình thường."""
        self.emulate_network_conditions(offline=False, latency=0, download_kbps=-1, upload_kbps=-1)
