from setuptools import setup

setup(
    name="islander",
    description="Python code for ISLANDER",
    version="0.1",
    author="Ayesa",
    author_email="islander_aat@ayesa.com",
    packages=['islander',
              'islander.preprocess',
              'islander.util',
              'islander.optimization',
              'islander.model',
              'islander.model.consumption',
              'islander.model.consumption.layer'
              'islander.model.consumption.dataset',
              'islander.model.pv',
              'islander.model.wind',
    ],
    zip_safe=False,
    install_requires=['numpy',
                      'pandas',
                      'torch',
                      'scipy',
                      'torch',
                      'toolz',
                      'pytorch_lightning',
                      'pandas',
                      'sklearn',
                      'cvxopt',
                      'gekko',
                      'pyomo',
                      'pyeasyga',
                      ],
    include_package_data=True,
    setup_requires=[],
    tests_require=['pytest'],
    extras_require={
        'docs': [
            'sphinx'
        ]
    },
)
