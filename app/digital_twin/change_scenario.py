import time
import threading
from mininet.log import info


def linkDown(net): #Testing if twin registers a link going down
    info('\n*** [scenario] link s1 <-> s2 down\n')
    net.configLinkStatus('s1', 's2', 'down')


def linkUp(net): #Testing if twin registers a link going up
    info('\n*** [scenario] link s1 <-> s2 up\n')
    net.configLinkStatus('s1', 's2', 'up')


def addHost(net): #Testing if twin registers a new host connected to network
    info('\n*** [scenario] Adding host h4\n')
    s1 = net.get('s1')
    h4 = net.addHost('h4', ip='10.0.0.4/8')
    link = net.addLink(h4, s1)
    s1.attach(link.intf2)            # switchen må få vite om den nye porten
    h4.configDefault()               # setter IP/MAC på h4-eth0
    h4.cmd('ping -c1 10.0.0.1')      # Ryu ser bare hosts som har sendt trafikk


def startTraffic(net): #Testing traffic copying
    info('\n*** [scenario] Starting traffic h1 -> h3, 1 Mbit/s for 60 s\n')
    h1, h3 = net.get('h1', 'h3')
    h3.cmd('iperf -s -u > /dev/null 2>&1 &')
    h1.cmd('iperf -c %s -u -b 1M -t 60 > /dev/null 2>&1 &' % h3.IP()) # Starts a data stream

# (Seconds after start, function)
SCENARIO = [
    (30, linkDown),
    (60, linkUp),
    (90, addHost),
    (120, startTraffic),
]

def runScenario(net, scenario=SCENARIO, stop=None):
    """Simulates scenarios"""
    start = time.monotonic()
    for t, action in scenario:
        delay = t - (time.monotonic() - start)
        if stop is not None:
            if stop.wait(max(0, delay)):     # returnerer True hvis vi skal avbryte
                return
        else:
            time.sleep(max(0, delay))
        action(net)
    info('\n*** [scenario] Done\n')

def startScenario(net, scenario=SCENARIO):
    """Starts a thread for """
    stop = threading.Event()
    t = threading.Thread(target=runScenario, args=(net, scenario, stop), daemon=True)
    t.start()
    return stop