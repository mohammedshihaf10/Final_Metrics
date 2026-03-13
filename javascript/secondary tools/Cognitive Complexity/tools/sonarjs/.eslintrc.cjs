module.exports = {
  root: true,
  env: {
    es6: true,
    node: true,
  },
  parserOptions: {
    ecmaVersion: 2021,
    sourceType: 'module',
  },
  plugins: ['sonarjs'],
  rules: {
    'sonarjs/cognitive-complexity': ['warn', 5],
    'no-unused-vars': 'off',
  },
};
