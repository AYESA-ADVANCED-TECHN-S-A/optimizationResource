import sys
from islander.util.config import get_opts_config
from islander.optimization.storage.energy_storage import calculate_storage


if __name__ == '__main__':
    opts = get_opts_config(sys.argv[1])
    calculate_storage(data_folder=opts.storage_folder,
                      data_file=opts.storage_file,
                      result_folder=opts.result_storage_folder,
                      figure_folder=opts.figure_storage_folder,
                      excel=opts.excel)
