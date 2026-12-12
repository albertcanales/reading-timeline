try:
    import logging as log
    from args import Args, DataArgs
    from logs import set_log_verbosity
    from yml import read_yml
    from goodreads import read_goodreads
    from data import Data
    from params import Params
    from processor import Processor
    from drawer import draw
except ModuleNotFoundError:
    log.error(
        "Modules not found. Ensure you have installed dependencies with *make build*"
    )
    exit(1)


def main():
    # Read arguments
    args = Args()
    set_log_verbosity(args.get_verbosity())
    data_args = DataArgs(from_=args.get_from(), to=args.get_to())

    # Read data file
    log.info("Reading input data...")
    data_dict = read_yml(args.get_data_file())
    if args.get_goodreads_file() is not None:
        log.info("Reading Goodreads export...")
        category_ids = [c["id"] for c in data_dict.get("categories") or []]
        data_dict["books"] = read_goodreads(args.get_goodreads_file(), category_ids)
    data = Data(data_dict, data_args)
    log.info(data)

    # Read params file
    log.info("Reading parameters...")
    params_dict = read_yml(args.get_params_file())
    params = Params(params_dict)

    # Process data using the parameters
    log.info("Applying parameters to data...")
    process = Processor(data, params)

    # Draw the image from processed data and parameters
    log.info("Drawing SVG...")
    draw(args.get_output_file(), params, process)
    log.info("Drawing done")


if __name__ == "__main__":
    main()
