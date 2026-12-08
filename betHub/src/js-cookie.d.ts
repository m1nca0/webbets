declare module "js-cookie" {
  const Cookies: {
    get(name: string): string | undefined;
  };

  export default Cookies;
}
