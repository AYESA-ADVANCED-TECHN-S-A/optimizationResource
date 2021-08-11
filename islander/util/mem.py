from collections import namedtuple


def get_mem_info():
    """
    Return a dictionary with memory information (in Linux systems).
    """
    MemInfoEntry = namedtuple('MemInfoEntry', ['value', 'unit'])
    mem_info = {}
    with open('/proc/meminfo') as file:
        for line in file:
            key, value, *unit = line.strip().split()
            mem_info[key.rstrip(':')] = MemInfoEntry(value, unit)
    return mem_info


def get_busymem_mb():
    """
    Return the busy RAM space in Gigabits (in Linux systems).
    """
    mem_info = get_mem_info()
    busymem_gb = (float(mem_info['MemTotal'].value) -
                  float(mem_info['MemFree'].value)) / 10**3
    return busymem_gb


if __name__ == '__main__':
    from pprint import pprint
    pprint(get_busymem_mb())
