FROM python:3.10

WORKDIR /usr/src/app/
COPY ./ ./models_used_72

# Install base utilities
RUN apt-get update \
    && apt-get install -y build-essential \
    && apt-get install -y wget \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install miniconda
ENV CONDA_DIR /opt/conda
RUN wget --quiet https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O ~/miniconda.sh && \
    /bin/bash ~/miniconda.sh -b -p /opt/conda

# Put conda in path so we can use conda activate
ENV PATH=$CONDA_DIR/bin:$PATH

# Intall libraries
RUN pip install --no-cache-dir --upgrade -r ./models_used_72/requirements.txt
RUN conda install -c conda-forge scip


RUN mkdir -p ./models_used_72/var/log/models_used_72
WORKDIR /usr/src/app/models_used_72

ENTRYPOINT ["python3", "-u", "pyomo-opt_multiple_executions.py"]