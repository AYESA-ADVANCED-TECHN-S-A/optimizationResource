from setuptools import setup

setup(
    name="islander",
    description="Python code for ISLANDER",
    version="0.0.1",
    author="Ayesa",
    author_email="cperales@ayesa.com",
    packages=['islander',
              'islander.preprocess',
              'islander.util',
              'islander.model',
              'islander.model.variants',
              'islander.model.variants.datasets',
              'islander.model.variants.feed_in',
    ],
    zip_safe=False,
    install_requires=['numpy',
                      'pandas',
                      'sklearn',
                      'scipy',
                      'torch',
                      'toolz',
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