#!/usr/bin/env python3
"""DHCP server/client simulator — zero deps."""
import time

class DHCPServer:
    def __init__(self, subnet="192.168.1", start=100, end=200, lease_time=3600):
        self.pool = [f"{subnet}.{i}" for i in range(start, end+1)]
        self.leases = {}  # mac -> (ip, expiry)
        self.lease_time = lease_time
    def discover(self, mac):
        # Check existing lease
        if mac in self.leases:
            ip, exp = self.leases[mac]
            return {"type": "OFFER", "ip": ip, "mac": mac}
        if not self.pool: return None
        ip = self.pool.pop(0)
        return {"type": "OFFER", "ip": ip, "mac": mac}
    def request(self, mac, ip):
        self.leases[mac] = (ip, time.time() + self.lease_time)
        return {"type": "ACK", "ip": ip, "mac": mac, "lease": self.lease_time}
    def release(self, mac):
        if mac in self.leases:
            ip, _ = self.leases.pop(mac)
            self.pool.append(ip)
            return True
        return False

class DHCPClient:
    def __init__(self, mac):
        self.mac = mac; self.ip = None
    def obtain(self, server):
        offer = server.discover(self.mac)
        if not offer: return False
        ack = server.request(self.mac, offer["ip"])
        self.ip = ack["ip"]; return True

def test():
    server = DHCPServer(start=100, end=102)
    c1, c2, c3, c4 = [DHCPClient(f"AA:BB:CC:DD:EE:0{i}") for i in range(4)]
    assert c1.obtain(server) and c1.ip == "192.168.1.100"
    assert c2.obtain(server) and c2.ip == "192.168.1.101"
    assert c3.obtain(server) and c3.ip == "192.168.1.102"
    assert not c4.obtain(server)  # pool exhausted
    server.release(c2.mac)
    assert c4.obtain(server) and c4.ip == "192.168.1.101"  # reused
    print(f"Assigned: c1={c1.ip}, c3={c3.ip}, c4={c4.ip}")
    print("All tests passed!")

if __name__ == "__main__": test()
