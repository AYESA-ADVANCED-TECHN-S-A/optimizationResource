from setuptools import setup

setup(
    name="islander",
    description="Python code for ISLANDER",
    version="0.1",
    author="Ayesa",
    author_email="islander_aat@ayesa.com",
    packages=['islander',
              'islander.model',
              'islander.model.battery',
              'islander.model.h2_storage',
              'islander.model.pv',
              'islander.model.wind',
              'islander.optimization',
              'islander.optimization.genetic',
              'islander.optimization.pyomo',
              'islander.optimization.pyomo.deprecated',
              'islander.optimization.pyomo.deprecated.problem1',
              'islander.optimization.pyomo.deprecated.problem2',
              'islander.optimization.storage',
              'islander.plot',
              'islander.plot.deprecated',
              'islander.preprocess',
              'islander.util',
    ],
    zip_safe=False,
    install_requires=['numpy',
                      'pandas',
                      'matplotlib',
                      'scipy',
                      'sklearn',
                      'cvxopt',
                      'toolz',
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

