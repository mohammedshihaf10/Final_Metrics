module.exports = {
  root: true,
  parser: '@typescript-eslint/parser',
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
