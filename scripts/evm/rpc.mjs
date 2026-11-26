import {
  createPublicClient, decodeErrorResult, decodeFunctionResult, encodeFunctionData,
  http, parseAbi, RpcRequestError,
} from 'viem';
import assert from 'node:assert/strict';

export const endpoints = {
  1: 'https://eth.drpc.org',
  8453: 'https://base-rpc.publicnode.com',
};

export async function pinnedReader(chain, anchor, recorded) {
  const client = recorded ? undefined : createPublicClient({
    transport: http(endpoints[chain], { retryCount: 1, timeout: 20_000 }),
  });
  const calls = {};
  if (client) {
    assert.equal(await client.getChainId(), chain);
    const block = await client.request({
      method: 'eth_getBlockByNumber', params: [anchor.number, false],
    });
    for (const field of ['number', 'hash', 'timestamp']) {
      assert.equal(block[field], anchor[field], `Block anchor mismatch for ${chain} ${field}`);
    }
  }

  async function read(address, declaration, args = [], expectedErrors = []) {
    const abi = parseAbi([`function ${declaration}`, ...expectedErrors]);
    assert.equal(abi[0].stateMutability, 'view', 'Only view methods may be collected');
    const functionName = abi[0].name;
    const data = encodeFunctionData({ abi, functionName, args });
    const to = address.toLowerCase();
    const key = `${to}/${data}`;
    if (!(key in calls)) {
      if (recorded) {
        assert.ok(Object.hasOwn(recorded, key), `Missing pinned response for ${chain} ${key}`);
        calls[key] = recorded[key];
      } else {
        try {
          calls[key] = { result: await client.request({
            method: 'eth_call', params: [{ to, data }, anchor.number],
          }) };
        } catch (error) {
          const rpc = error.walk?.(cause => cause instanceof RpcRequestError);
          const errorData = rpc?.cause?.data ?? rpc?.data;
          if (!expectedErrors.length || typeof errorData !== 'string') throw error;
          calls[key] = { revert: errorData };
        }
      }
    }

    const response = calls[key];
    if ('revert' in response) {
      assert.ok(expectedErrors.length, `Unexpected pinned revert for ${chain} ${key}`);
      const { errorName, args: values } = decodeErrorResult({ abi, data: response.revert });
      assert.ok(expectedErrors.some(declaration => declaration.startsWith(`error ${errorName}(`)),
        `Unexpected contract error ${errorName}`);
      return { errorName, args: values };
    }
    return decodeFunctionResult({ abi, functionName, data: response.result });
  }

  return {
    read,
    finish() {
      if (recorded) assert.deepEqual(Object.keys(calls).sort(), Object.keys(recorded).sort());
      return calls;
    },
  };
}
